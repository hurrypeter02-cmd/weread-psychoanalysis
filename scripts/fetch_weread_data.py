#!/usr/bin/env python3
"""Fetch WeRead data and normalize it for entertainment psychoanalysis."""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests


API_URL = "https://i.weread.qq.com/api/agent/gateway"
SKILL_VERSION = "1.0.5"
MAX_NOTEBOOK_PAGES = 50
MAX_BOOK_DETAIL = 80
MAX_REVIEWS_PER_BOOK = 80

THEME_KEYWORDS = {
    "权力": ["权力", "政治", "领导", "统治", "制度", "组织", "商业", "管理"],
    "亲密": ["亲密", "爱情", "婚姻", "关系", "家庭", "伴侣", "孤独"],
    "孤独": ["孤独", "异乡", "流浪", "局外", "边缘", "独处"],
    "死亡": ["死亡", "有限", "衰老", "生命", "传记", "历史", "墓", "告别"],
    "秩序": ["秩序", "规则", "法律", "纪律", "系统", "方法"],
    "自由": ["自由", "选择", "责任", "逃离", "冒险", "远方"],
    "知识": ["科学", "哲学", "历史", "心理", "经济", "社会", "认知", "学习"],
    "身份": ["自我", "身份", "人格", "成长", "成为", "人生"],
    "道德": ["正义", "善恶", "伦理", "道德", "罪", "审判"],
    "信仰": ["宗教", "灵性", "佛", "基督", "神", "信仰", "禅"],
    "审美": ["艺术", "诗", "文学", "美", "音乐", "电影"],
    "社会评价": ["成功", "失败", "评价", "名声", "阶层", "财富", "地位"],
}

INTENTION_KEYWORDS = {
    "求知": ["科学", "历史", "哲学", "经济", "认知", "方法", "学习"],
    "逃避": ["幻想", "武侠", "悬疑", "冒险", "异世界", "远方", "逃离"],
    "修复": ["疗愈", "心理", "创伤", "安全感", "孤独", "自卑", "痛苦"],
    "升华": ["艺术", "诗", "哲学", "意义", "审美", "精神"],
    "自我确认": ["自我", "人格", "成长", "成为", "身份"],
    "身份展示": ["成功", "管理", "商业", "领导", "传记", "投资"],
    "关系理解": ["亲密", "爱情", "婚姻", "家庭", "关系"],
    "控制补偿": ["秩序", "方法", "系统", "计划", "规则", "效率"],
    "意义追问": ["意义", "死亡", "存在", "虚无", "自由", "责任"],
}


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def fetch(api_name: str, **params: Any) -> dict[str, Any]:
    key = os.environ.get("WEREAD_API_KEY")
    if not key:
        raise SystemExit("请先设置 WEREAD_API_KEY 环境变量")
    body = {"api_name": api_name, "skill_version": SKILL_VERSION, **params}
    res = requests.post(
        API_URL,
        json=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        timeout=25,
    )
    res.raise_for_status()
    data = res.json()
    if data.get("errcode"):
        raise RuntimeError(f"API 错误 {api_name}: {data.get('errcode')}")
    return data


def write_raw(raw_dir: Path, name: str, data: Any) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    (raw_dir / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def sec_to_hours(seconds: Any) -> float:
    try:
        return round(float(seconds or 0) / 3600, 1)
    except (TypeError, ValueError):
        return 0.0


def ts_for_year(year: int) -> int:
    return int(datetime(year, 6, 15, tzinfo=timezone.utc).timestamp())


def book_text(book: dict[str, Any]) -> str:
    return " ".join(
        str(book.get(key, ""))
        for key in ("title", "author", "category", "intro", "publisher")
        if book.get(key)
    )


def scan_keywords(text: str, mapping: dict[str, list[str]]) -> Counter:
    counter: Counter = Counter()
    for name, words in mapping.items():
        for word in words:
            if word and word in text:
                counter[name] += 1
    return counter


def evidence_item(
    ev_id: str,
    source: str,
    kind: str,
    text: str,
    weight: str = "medium",
    confidence: str = "medium",
    contains_user_text: bool = False,
    ts: Any = None,
) -> dict[str, Any]:
    return {
        "id": ev_id,
        "source": source,
        "kind": kind,
        "weight": weight,
        "confidence": confidence,
        "contains_user_text": contains_user_text,
        "timestamp": ts,
        "text": text[:600],
    }


def fetch_all_notebooks(raw_dir: Path) -> list[dict[str, Any]]:
    books: list[dict[str, Any]] = []
    last_sort = None
    for page in range(MAX_NOTEBOOK_PAGES):
        params: dict[str, Any] = {"count": 20}
        if last_sort is not None:
            params["lastSort"] = last_sort
        data = fetch("/user/notebooks", **params)
        write_raw(raw_dir, f"notebooks_{page + 1:02d}", data)
        page_books = data.get("books", []) or []
        books.extend(page_books)
        if not data.get("hasMore") or not page_books:
            break
        last_sort = page_books[-1].get("sort")
        time.sleep(0.15)
    return books


def fetch_book_notes(raw_dir: Path, notebooks: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    marks: list[dict[str, Any]] = []
    reviews: list[dict[str, Any]] = []
    sorted_books = sorted(
        notebooks,
        key=lambda b: b.get("reviewCount", 0) + b.get("noteCount", 0) + b.get("bookmarkCount", 0),
        reverse=True,
    )
    for item in sorted_books[:MAX_BOOK_DETAIL]:
        book = item.get("book", {}) or {}
        book_id = book.get("bookId") or item.get("bookId")
        title = book.get("title") or book_id
        if not book_id:
            continue
        safe_id = re.sub(r"[^A-Za-z0-9_-]+", "_", str(book_id))[:80]
        try:
            bookmark_data = fetch("/book/bookmarklist", bookId=book_id)
            write_raw(raw_dir, f"bookmarklist_{safe_id}", bookmark_data)
            for mark in bookmark_data.get("updated", []) or []:
                text = mark.get("markText")
                if text:
                    marks.append({"bookId": book_id, "title": title, **mark})
        except Exception as exc:  # noqa: BLE001 - raw collection should continue
            write_raw(raw_dir, f"bookmarklist_{safe_id}_error", {"error": str(exc)})
        time.sleep(0.15)

        synckey = 0
        fetched = 0
        for page in range(10):
            try:
                review_data = fetch("/review/list/mine", bookid=book_id, synckey=synckey, count=20)
                write_raw(raw_dir, f"mine_reviews_{safe_id}_{page + 1:02d}", review_data)
                for wrapper in review_data.get("reviews", []) or []:
                    review = wrapper.get("review", {}) if isinstance(wrapper, dict) else {}
                    content = review.get("content")
                    if content:
                        reviews.append({"bookId": book_id, "title": title, **review})
                        fetched += 1
                if not review_data.get("hasMore") or fetched >= MAX_REVIEWS_PER_BOOK:
                    break
                synckey = review_data.get("synckey", synckey)
            except Exception as exc:  # noqa: BLE001
                write_raw(raw_dir, f"mine_reviews_{safe_id}_{page + 1:02d}_error", {"error": str(exc)})
                break
            time.sleep(0.15)
    return marks, reviews


def normalize(
    shelf: dict[str, Any],
    overall: dict[str, Any],
    yearly: dict[str, dict[str, Any]],
    notebooks: list[dict[str, Any]],
    marks: list[dict[str, Any]],
    reviews: list[dict[str, Any]],
) -> dict[str, Any]:
    books = shelf.get("books", []) or []
    albums = shelf.get("albums", []) or []
    mp_count = 1 if shelf.get("mp") else 0
    public_count = sum(1 for b in books if not b.get("secret")) + sum(
        1 for a in albums if not (a.get("albumInfoExtra", {}) or {}).get("secret")
    )
    private_count = sum(1 for b in books if b.get("secret")) + sum(
        1 for a in albums if (a.get("albumInfoExtra", {}) or {}).get("secret")
    ) + mp_count
    finished_count = sum(1 for b in books if b.get("finishReading"))
    note_total = sum(
        int(item.get("reviewCount", 0) or 0)
        + int(item.get("noteCount", 0) or 0)
        + int(item.get("bookmarkCount", 0) or 0)
        for item in notebooks
    )

    normalized_books = []
    text_parts: list[str] = []
    evidence: list[dict[str, Any]] = []
    theme_counter: Counter = Counter()
    intention_counter: Counter = Counter()

    for idx, book in enumerate(books):
        normalized = {
            "book_id": book.get("bookId"),
            "title": book.get("title"),
            "author": book.get("author"),
            "category": book.get("category"),
            "status": "finished" if book.get("finishReading") else "unfinished",
            "secret": bool(book.get("secret")),
            "is_top": bool(book.get("isTop")),
            "read_update_time": book.get("readUpdateTime"),
            "note_count": 0,
        }
        normalized_books.append(normalized)
        txt = book_text(book)
        text_parts.append(txt)
        theme_counter.update(scan_keywords(txt, THEME_KEYWORDS))
        intention_counter.update(scan_keywords(txt, INTENTION_KEYWORDS))
        if book.get("secret"):
            evidence.append(
                evidence_item(
                    f"ev_shelf_private_{idx:03d}",
                    "shelf",
                    "privacy_pattern",
                    f"私密阅读：《{book.get('title', '未知')}》，分类 {book.get('category', '未知')}。",
                    "medium",
                    "medium",
                    False,
                    book.get("readUpdateTime"),
                )
            )

    for idx, item in enumerate(notebooks):
        book = item.get("book", {}) or {}
        total = int(item.get("reviewCount", 0) or 0) + int(item.get("noteCount", 0) or 0) + int(item.get("bookmarkCount", 0) or 0)
        if total <= 0:
            continue
        evidence.append(
            evidence_item(
                f"ev_notebook_{idx:03d}",
                "notebooks",
                "note_density",
                f"《{book.get('title', '未知')}》共有 {total} 条笔记/划线/书签，其中想法 {item.get('reviewCount', 0)}，划线 {item.get('noteCount', 0)}。",
                "high" if total >= 20 else "medium",
                "high",
                False,
                item.get("sort"),
            )
        )
        txt = book_text(book)
        theme_counter.update(scan_keywords(txt, THEME_KEYWORDS))
        intention_counter.update(scan_keywords(txt, INTENTION_KEYWORDS))

    for idx, mark in enumerate(marks[:120]):
        text = str(mark.get("markText", "")).strip()
        if not text:
            continue
        evidence.append(
            evidence_item(
                f"ev_mark_{idx:03d}",
                "bookmarklist",
                "underline",
                f"《{mark.get('title', '未知')}》划线：{text}",
                "high",
                "high",
                True,
                mark.get("createTime"),
            )
        )
        theme_counter.update(scan_keywords(text, THEME_KEYWORDS))
        intention_counter.update(scan_keywords(text, INTENTION_KEYWORDS))

    first_person = 0
    negation = 0
    metaphor = 0
    abstract = 0
    for idx, review in enumerate(reviews[:120]):
        content = str(review.get("content", "")).strip()
        if not content:
            continue
        evidence.append(
            evidence_item(
                f"ev_review_{idx:03d}",
                "review",
                "user_note",
                f"《{review.get('title', '未知')}》想法：{content}",
                "high",
                "high",
                True,
                review.get("createTime"),
            )
        )
        first_person += len(re.findall(r"我|自己|本人", content))
        negation += len(re.findall(r"不|没有|无法|不能|并非|不是", content))
        metaphor += len(re.findall(r"像|仿佛|如同|好比|隐喻", content))
        abstract += len(re.findall(r"意义|价值|自由|责任|存在|关系|结构|秩序|自我|欲望", content))
        theme_counter.update(scan_keywords(content, THEME_KEYWORDS))
        intention_counter.update(scan_keywords(content, INTENTION_KEYWORDS))

    yearly_data = [
        {
            "year": year,
            "read_days": data.get("readDays", 0),
            "total_read_hours": sec_to_hours(data.get("totalReadTime")),
        }
        for year, data in sorted(yearly.items())
    ]

    prefer_categories = [
        {
            "name": item.get("categoryTitle"),
            "hours": sec_to_hours(item.get("readingTime")),
            "books": item.get("readingCount", 0),
        }
        for item in overall.get("preferCategory", []) or []
    ]

    prefer_authors = [
        {
            "name": item.get("name"),
            "books": item.get("count", 0),
            "read_time": item.get("readTime", ""),
        }
        for item in overall.get("preferAuthor", []) or []
    ]

    summary = {
        "visible_shelf_items": len(books) + len(albums) + mp_count,
        "ebook_count": len(books),
        "album_count": len(albums),
        "mp_count": mp_count,
        "public_count": public_count,
        "private_count": private_count,
        "finished_count": finished_count,
        "unfinished_count": max(0, len(books) - finished_count),
        "total_read_hours": sec_to_hours(overall.get("totalReadTime")),
        "read_days": overall.get("readDays", 0),
        "note_total": note_total,
        "wr_read_hours": sec_to_hours(overall.get("wrReadTime")),
        "wr_listen_hours": sec_to_hours(overall.get("wrListenTime")),
    }

    return {
        "generated_at": now_iso(),
        "summary": summary,
        "evidence": evidence,
        "signals": {
            "themes": [
                {"name": name, "score": score, "evidence_ids": []}
                for name, score in theme_counter.most_common(16)
            ],
            "intentions": [
                {"name": name, "score": score, "evidence_ids": []}
                for name, score in intention_counter.most_common(16)
            ],
            "language": {
                "first_person_count": first_person,
                "negation_count": negation,
                "metaphor_count": metaphor,
                "abstract_word_count": abstract,
            },
            "prefer_categories": prefer_categories,
            "prefer_authors": prefer_authors,
            "yearly": yearly_data,
        },
        "books": normalized_books,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    out = args.output
    raw_dir = out / "raw"
    out.mkdir(parents=True, exist_ok=True)

    shelf = fetch("/shelf/sync")
    write_raw(raw_dir, "shelf_sync", shelf)
    overall = fetch("/readdata/detail", mode="overall", baseTime=0)
    write_raw(raw_dir, "readdata_overall", overall)

    this_year = datetime.now().year
    regist_ts = overall.get("registTime")
    if regist_ts:
        start_year = datetime.fromtimestamp(regist_ts, tz=timezone.utc).year
    else:
        start_year = this_year - 2

    yearly: dict[str, dict[str, Any]] = {}
    for year in range(start_year, this_year + 1):
        data = fetch("/readdata/detail", mode="annually", baseTime=ts_for_year(year))
        yearly[str(year)] = data
        write_raw(raw_dir, f"readdata_{year}", data)
        time.sleep(0.15)

    notebooks = fetch_all_notebooks(raw_dir)
    marks, reviews = fetch_book_notes(raw_dir, notebooks)
    profile = normalize(shelf, overall, yearly, notebooks, marks, reviews)
    (out / "profile_input.json").write_text(
        json.dumps(profile, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"profile_input.json written: {out / 'profile_input.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
