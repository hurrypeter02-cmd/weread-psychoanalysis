#!/usr/bin/env python3
"""Render an entertainment-oriented WeRead psychoanalysis HTML report.

V2 renders a magazine-style longform report. Analysis agents are pluggable JSON
manifests under references/agents; the renderer only consumes their metadata.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "assets" / "template.html"
AGENTS_DIR = ROOT / "references" / "agents"

CHAPTERS = [
    {
        "id": "shelf",
        "anchor": "shelf",
        "no": "01",
        "title": "书架轮廓",
        "lead": "先不解释你是谁，只看你留下了什么：书架、笔记、阅读时长和主题密度构成这份报告的事实底座。",
        "agents": ["evidence"],
        "sections": ["evidence_map"],
    },
    {
        "id": "desire",
        "anchor": "desire",
        "no": "02",
        "title": "阅读欲望",
        "lead": "阅读不只是知识输入，也可能是在把混乱经验转译为概念、秩序和可承受的叙事。",
        "agents": ["intent", "freudian"],
        "sections": ["reading_intention", "psychodynamic"],
    },
    {
        "id": "tension",
        "anchor": "tension",
        "no": "03",
        "title": "人格张力",
        "lead": "这一章不把你贴成某种人格类型，而是观察公开身份、私下兴趣和精神议题之间的张力。",
        "agents": ["jungian"],
        "sections": ["jungian"],
    },
    {
        "id": "metaphor",
        "anchor": "metaphor",
        "no": "04",
        "title": "深层隐喻",
        "lead": "最深的解释必须最谨慎。这里的拉康、客体关系和心理动力，只作为象征性读法，不作为事实判断。",
        "agents": ["lacanian", "object_relations", "freudian"],
        "sections": ["lacanian", "psychodynamic"],
    },
    {
        "id": "existence",
        "anchor": "existence",
        "no": "05",
        "title": "存在问题",
        "lead": "当书架反复靠近死亡、自由、孤独和意义，它就不只是兴趣清单，也像是在组织一种人生叙事。",
        "agents": ["existential_hermeneutic"],
        "sections": ["existential"],
    },
    {
        "id": "language",
        "anchor": "language",
        "no": "06",
        "title": "语言指纹",
        "lead": "笔记里的第一人称、否定、抽象词和比喻，会暴露思考如何组织自己，但它们只能辅助解释，不能替代本人。",
        "agents": ["semiotic_language"],
        "sections": ["language"],
    },
]

TONE_VARS = {
    "ink": "--ink",
    "gold": "--gold",
    "wine": "--wine",
    "amber": "--amber",
    "blue": "--blue",
    "green": "--green",
    "stone": "--stone",
    "slate": "--slate",
    "charcoal": "--charcoal",
}

RISK_LABELS = {
    "strong_observation": "强证据观察",
    "moderate_hypothesis": "中等解释假说",
    "playful_speculation": "娱乐性深读",
}

CONFIDENCE_LABELS = {
    "high": "高",
    "medium": "中",
    "low": "低",
    "unknown": "未知",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def clean_text(value: Any, limit: int = 180) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    text = re.sub(r"\s*\((?:Z-Library|z-library|1lib\.sk|z-lib\.sk)[^)]+\)", "", text, flags=re.I)
    text = text.replace("[插图]", "")
    if "redirection" in text.lower() and len(text) < 80:
        text = "该条目疑似为平台跳转或文件占位，已在展示中弱化。"
    if len(text) > limit:
        return text[:limit].rstrip() + "……"
    return text


def load_agents() -> dict[str, dict[str, Any]]:
    agents: dict[str, dict[str, Any]] = {}
    if not AGENTS_DIR.exists():
        return agents
    for path in sorted(AGENTS_DIR.glob("*.json")):
        data = load_json(path)
        if isinstance(data, dict) and data.get("id"):
            agents[str(data["id"])] = data
    return agents


def evidence_lookup(profile: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        item["id"]: item
        for item in profile.get("evidence", [])
        if isinstance(item, dict) and item.get("id")
    }


def section_claims(analysis: dict[str, Any], names: list[str]) -> list[dict[str, Any]]:
    sections = analysis.get("sections", {})
    claims: list[dict[str, Any]] = []
    for name in names:
        value = sections.get(name, [])
        if isinstance(value, list):
            claims.extend(item for item in value if isinstance(item, dict))
    return claims


def claim_ids(claims: list[dict[str, Any]], key: str = "supporting_evidence_ids") -> list[str]:
    ids: list[str] = []
    for claim in claims:
        for item in claim.get(key, []) or []:
            item = str(item)
            if item and item not in ids:
                ids.append(item)
    return ids


def avatar_text(agent: dict[str, Any]) -> str:
    reps = agent.get("representatives") or []
    if reps and isinstance(reps[0], dict):
        name = str(reps[0].get("name", "A"))
    else:
        name = str(agent.get("name", "A"))
    latin = re.findall(r"[A-Za-z]", name)
    if latin:
        return "".join(latin[:2]).upper()
    return name[:1] or "A"


def tone_style(agent: dict[str, Any]) -> str:
    tone = str(agent.get("visual_tone", "green"))
    return f"--tone: var({TONE_VARS.get(tone, '--green')})"


def representatives(agent: dict[str, Any]) -> str:
    reps = agent.get("representatives") or []
    parts = []
    for rep in reps:
        if isinstance(rep, dict):
            role = rep.get("role")
            parts.append(f"{rep.get('name', '')}（{role}）" if role else str(rep.get("name", "")))
    return "、".join(part for part in parts if part)


def render_agent_lens(agent_ids: list[str], agents: dict[str, dict[str, Any]]) -> str:
    cards = []
    for agent_id in agent_ids:
        agent = agents.get(agent_id)
        if not agent:
            continue
        keywords = "".join(
            f'<span class="keyword">{esc(item)}</span>'
            for item in agent.get("keywords", [])[:6]
        )
        tags = " / ".join(str(item) for item in agent.get("safety_tags", [])[:4])
        quote = agent.get("quote", {}) if isinstance(agent.get("quote"), dict) else {}
        cards.append(
            f"""
            <aside class="agent-lens" style="{esc(tone_style(agent))}">
              <div class="agent-title">
                <span class="avatar">{esc(avatar_text(agent))}</span>
                <span>{esc(agent.get('name', agent_id))}</span>
              </div>
              <div class="rep">{esc(agent.get('school', ''))}：{esc(representatives(agent))}</div>
              <p>{esc(agent.get('role', ''))}</p>
              <div class="keywords">{keywords}</div>
              <div class="safety-tags">边界：{esc(tags)}</div>
              <div class="quote"><strong>{esc(quote.get('text', ''))}</strong>{esc(quote.get('source', ''))}</div>
            </aside>
            """
        )
    return "".join(cards)


def render_agent_roster(agent_ids: list[str], agents: dict[str, dict[str, Any]]) -> str:
    cards = []
    for agent_id in agent_ids:
        agent = agents.get(agent_id)
        if not agent:
            continue
        keywords = " / ".join(str(item) for item in agent.get("keywords", [])[:3])
        cards.append(
            f"""
            <div class="agent-mini" style="{esc(tone_style(agent))}">
              <span class="avatar">{esc(avatar_text(agent))}</span>
              <div>
                <b>{esc(agent.get('name', agent_id))}</b>
                <span>{esc(agent.get('school', ''))} · {esc(keywords)}</span>
              </div>
            </div>
            """
        )
    return f'<div class="agent-roster">{"".join(cards)}</div>'


def render_stats(summary: dict[str, Any], signals: dict[str, Any]) -> str:
    top_theme = "暂无"
    themes = signals.get("themes", [])
    if themes and isinstance(themes[0], dict):
        top_theme = str(themes[0].get("name", "暂无"))
    items = [
        (summary.get("visible_shelf_items", 0), "书架条目"),
        (summary.get("total_read_hours", 0), "阅读小时"),
        (summary.get("note_total", 0), "笔记/划线/书签"),
        (top_theme, "最突出的主题"),
    ]
    return "".join(
        f'<div class="stat"><strong>{esc(value)}</strong><span>{esc(label)}</span></div>'
        for value, label in items
    )


def render_bars(items: list[dict[str, Any]], title: str, max_items: int = 8) -> str:
    clean_items = [item for item in items if isinstance(item, dict) and item.get("name")]
    if not clean_items:
        return f'<div class="panel"><div class="panel-title">{esc(title)}</div><p>暂无可展示数据。</p></div>'
    max_score = max(float(item.get("score", 1) or 1) for item in clean_items[:max_items]) or 1
    rows = []
    for item in clean_items[:max_items]:
        score = float(item.get("score", 0) or 0)
        width = max(6, min(100, round(score / max_score * 100)))
        rows.append(
            f"""
            <div class="bar-row">
              <span>{esc(item.get('name'))}</span>
              <span class="bar-track"><span class="bar-fill" style="--w:{width}%"></span></span>
              <span>{esc(item.get('score', 0))}</span>
            </div>
            """
        )
    return f'<div class="panel"><div class="panel-title">{esc(title)}</div><div class="bars">{"".join(rows)}</div></div>'


def render_evidence(ids: list[str], evidence: dict[str, dict[str, Any]], title: str = "证据摘录") -> str:
    snippets = []
    for ev_id in ids:
        item = evidence.get(ev_id)
        if not item:
            continue
        text = clean_text(item.get("text", ""), 220)
        if not text:
            continue
        snippets.append(
            f"""
            <div class="evidence">
              <b>{esc(title)}</b>
              <blockquote>{esc(text)}</blockquote>
              <span class="ev-id">{esc(ev_id)} · {esc(item.get('source', ''))} · {esc(item.get('confidence', ''))}</span>
            </div>
            """
        )
        if len(snippets) >= 3:
            break
    return "".join(snippets) or (
        '<div class="evidence"><b>证据摘录</b><blockquote>该章节主要来自聚合统计，暂无适合公开展示的短句。</blockquote></div>'
    )


def preferred_evidence_ids(
    evidence: dict[str, dict[str, Any]],
    chapter_id: str,
    ids: list[str] | None = None,
    limit: int = 3,
) -> list[str]:
    """Pick readable evidence. Keep shelf stats for the shelf chapter; prefer user text elsewhere."""
    pool = [evidence[ev_id] for ev_id in (ids or []) if ev_id in evidence]
    if len(pool) < limit:
        seen = {item.get("id") for item in pool}
        pool.extend(item for item in evidence.values() if item.get("id") not in seen)

    def score(item: dict[str, Any]) -> tuple[int, int]:
        text = str(item.get("text", ""))
        kind = str(item.get("kind", ""))
        source = str(item.get("source", ""))
        value = 0
        if chapter_id == "shelf":
            if kind in {"note_density", "privacy_pattern"}:
                value += 20
        else:
            if item.get("contains_user_text"):
                value += 40
            if kind in {"user_note", "underline"}:
                value += 30
            if source in {"review", "bookmarklist"}:
                value += 20
            if kind == "note_density":
                value -= 10
            if kind == "privacy_pattern":
                value -= 20
        if "redirection" in text.lower():
            value -= 50
        if re.search("Z-Library|z-library|1lib\\.sk|z-lib\\.sk", text, re.I):
            value -= 12
        if len(text) > 30:
            value += 5
        return value, len(text)

    picked = sorted(pool, key=score, reverse=True)
    result = []
    for item in picked:
        ev_id = str(item.get("id", ""))
        if ev_id and ev_id not in result:
            result.append(ev_id)
        if len(result) >= limit:
            break
    return result


def render_claims(claims: list[dict[str, Any]], evidence: dict[str, dict[str, Any]], tone_agent: dict[str, Any] | None) -> str:
    cards = []
    tone = tone_style(tone_agent or {})
    for claim in claims[:5]:
        risk = RISK_LABELS.get(str(claim.get("risk_level", "")), str(claim.get("risk_level", "解释假说")))
        confidence = CONFIDENCE_LABELS.get(str(claim.get("confidence", "unknown")), str(claim.get("confidence", "unknown")))
        support_ids = preferred_evidence_ids(evidence, "claim", claim.get("supporting_evidence_ids", []) or [], limit=2)
        support = render_evidence(support_ids, evidence, "支持证据")
        counter_ids = claim.get("counter_evidence_ids", []) or []
        counter = render_evidence(counter_ids, evidence, "反证") if counter_ids else ""
        cards.append(
            f"""
            <article class="claim" style="{esc(tone)}">
              <h3>{esc(claim.get('claim', ''))}</h3>
              <p>{esc(claim.get('safe_wording', ''))}</p>
              <div class="meta-line">{esc(risk)} · 置信度：{esc(confidence)}</div>
              {support}
              {counter}
            </article>
            """
        )
    return f'<div class="claim-list">{"".join(cards)}</div>' if cards else ""


def render_cover(profile: dict[str, Any], analysis: dict[str, Any]) -> str:
    meta = analysis.get("meta", {})
    core = analysis.get("core_profile", {})
    summary = profile.get("summary", {})
    signals = profile.get("signals", {})
    title = meta.get("title", "书架里的另一个你")
    positioning = "一份基于微信读书数据的娱乐化阅读心理画像"
    return f"""
    <section class="screen cover" id="cover">
      <div>
        <div class="kicker">Entertainment Reading Profile</div>
        <h1>{esc(title)}</h1>
        <p class="subtitle">{esc(positioning)}</p>
        <div class="thesis">{esc(core.get('one_liner', '你不是在收集书，你是在收集能解释自己的语言。'))}</div>
        <div class="stats">{render_stats(summary, signals)}</div>
        <div class="light-note">轻提示：娱乐化解读，仅供自我观察，不是心理测评。</div>
      </div>
      <div class="cover-visual" aria-hidden="true">
        <div class="visual-card">
          <b>{esc(summary.get('visible_shelf_items', 0))}</b>
          <span>本书、笔记和阅读行为被整理为一份解释性地图。</span>
        </div>
      </div>
    </section>
    """


def render_map(agents: dict[str, dict[str, Any]]) -> str:
    steps = [
        ("书架轮廓", "先看事实，不解释人格。"),
        ("阅读欲望", "为什么反复靠近这些主题。"),
        ("人格张力", "公开身份和私下议题如何拉扯。"),
        ("深层隐喻", "谨慎进入拉康、客体关系和动力解释。"),
        ("存在问题", "死亡、自由、孤独、意义。"),
        ("语言指纹", "笔记如何组织自我叙事。"),
        ("反证与误判", "主动削弱过度解释。"),
        ("圆桌会议", "所有理论镜头最终合议。"),
    ]
    enabled = ["evidence", "intent", "freudian", "jungian", "lacanian", "object_relations", "existential_hermeneutic", "semiotic_language", "arbiter"]
    agent_strip = render_agent_roster(enabled, agents)
    timeline = "".join(f'<div class="step"><b>{esc(name)}</b>{esc(text)}</div>' for name, text in steps)
    return f"""
    <section class="screen" id="map">
      <div class="chapter-head">
        <div class="chapter-no">00</div>
        <div>
          <div class="kicker">Reading Map</div>
          <h2>这份报告如何阅读</h2>
          <p class="chapter-lead">它不是测评问卷，而是一条从证据走向解释、再回到反证的阅读路径。</p>
        </div>
      </div>
      <div class="timeline">{timeline}</div>
      <p class="map-note">多 Agent 不作为页面主角，而是作为章节里的理论镜头出现。你会先看到事实，再看到欲望、张力、隐喻和存在问题，最后由仲裁者把强证据、弱解释和误判风险分开。</p>
      {agent_strip}
    </section>
    """


def narrative_for(chapter_id: str, profile: dict[str, Any], analysis: dict[str, Any]) -> str:
    summary = profile.get("summary", {})
    core = analysis.get("core_profile", {})
    signals = profile.get("signals", {})
    language = signals.get("language", {})
    themes = ", ".join(str(item.get("name")) for item in signals.get("themes", [])[:4] if isinstance(item, dict))
    intentions = ", ".join(str(item.get("name")) for item in signals.get("intentions", [])[:4] if isinstance(item, dict))
    templates = {
        "shelf": [
            f"这份书架有 {summary.get('visible_shelf_items', 0)} 个可见条目、约 {summary.get('total_read_hours', 0)} 小时阅读和 {summary.get('note_total', 0)} 条笔记/划线/书签。它不像一次短暂兴趣，更像一个长期运转的内部资料库。",
            f"高频主题集中在 {themes or '若干主题'}。这些主题不能直接证明人格，却能说明你的注意力经常停在哪里。",
        ],
        "desire": [
            f"阅读意图里最突出的方向是 {intentions or '求知和自我理解'}。表层看是获取知识，中层看是建立秩序，深一层则可能是在把难以处理的经验变成可讨论、可命名的对象。",
            "弗洛伊德式镜头在这里不负责下结论，只负责提醒：升华有时不是逃避，而是把紧张感转化为思想、审美和系统。",
        ],
        "tension": [
            core.get("core_tension", "这里的张力不在于你属于哪一种人格，而在于你用什么身份面对外界，又把哪些问题留给阅读私下处理。"),
            "荣格式读法会把这种结构称为 persona 与 shadow 的相互牵引：一个部分负责展示、组织和解释，另一个部分保存更难公开的意义、脆弱或精神性议题。",
        ],
        "metaphor": [
            "深层隐喻章最容易过度解释，所以它只提供象征性读法。拉康关注你希望被谁看见，客体关系关注你如何处理亲密和边界，心理动力关注愿望如何被转译。",
            "这些镜头的价值不在于说出真相，而在于提供一组自我提问：我反复保存的主题，是在回应谁的目光？我想变成的理想自我，是否也在制造新的缺失？",
        ],
        "existence": [
            "当死亡、自由、孤独和意义反复出现在书架里，阅读就不只是知识活动，也像是一种存在论练习。",
            core.get("life_task", "它把人生经验组织成一个更能解释自己的故事，同时也提醒你：解释并不等于行动。"),
        ],
        "language": [
            f"笔记语言里，第一人称约 {language.get('first_person_count', 0)} 次，否定相关表达约 {language.get('negation_count', 0)} 次，抽象词约 {language.get('abstract_word_count', 0)} 次。",
            "语言不是人格本身，但它会留下思维的姿势：哪里需要边界，哪里需要概念，哪里反复把经验推向意义化。",
        ],
    }
    return "".join(f"<p>{esc(text)}</p>" for text in templates.get(chapter_id, []))


def render_chapter(chapter: dict[str, Any], profile: dict[str, Any], analysis: dict[str, Any], agents: dict[str, dict[str, Any]], evidence: dict[str, dict[str, Any]]) -> str:
    agent_ids = chapter["agents"]
    claims = section_claims(analysis, chapter["sections"])
    primary_agent = agents.get(agent_ids[0], {}) if agent_ids else {}
    ev_ids = preferred_evidence_ids(
        evidence,
        chapter["id"],
        claim_ids(claims) or analysis.get("core_profile", {}).get("supporting_evidence_ids", []),
    )
    extra = ""
    if chapter["id"] == "shelf":
        signals = profile.get("signals", {})
        extra = render_bars(signals.get("themes", []), "高频主题") + render_bars(signals.get("intentions", []), "阅读意图")
    elif chapter["id"] == "language":
        language = profile.get("signals", {}).get("language", {})
        extra = (
            '<div class="panel"><div class="panel-title">语言统计</div>'
            f"<p>第一人称：{esc(language.get('first_person_count', 0))}；否定词：{esc(language.get('negation_count', 0))}；"
            f"比喻词：{esc(language.get('metaphor_count', 0))}；抽象词：{esc(language.get('abstract_word_count', 0))}。</p></div>"
        )
    return f"""
    <section class="screen" id="{esc(chapter['anchor'])}">
      <div class="chapter-head">
        <div class="chapter-no">{esc(chapter['no'])}</div>
        <div>
          <div class="kicker">{esc(primary_agent.get('name', 'Analysis'))}</div>
          <h2>{esc(chapter['title'])}</h2>
          <p class="chapter-lead">{esc(chapter['lead'])}</p>
        </div>
      </div>
      <div class="story-grid">
        <div>
          <div class="story-copy">{narrative_for(chapter['id'], profile, analysis)}</div>
          {render_claims(claims, evidence, primary_agent)}
          {render_evidence(ev_ids, evidence)}
        </div>
        <div class="side">
          {render_agent_lens(agent_ids, agents)}
          {extra}
        </div>
      </div>
    </section>
    """


def render_risks(analysis: dict[str, Any], agents: dict[str, dict[str, Any]]) -> str:
    items = analysis.get("sections", {}).get("counter_evidence", [])
    if not isinstance(items, list):
        items = []
    defaults = [
        "未读多不等于逃避，也可能是未来兴趣池、资料囤积或阶段性计划。",
        "私密书不等于压抑，也可能只是展示边界、文件来源或平台使用习惯。",
        "高笔记密度不等于人格核心，只能说明那本书更容易激发记录。",
        "主题集中可能来自平台推荐、职业需求、近期事件或短期兴趣。",
    ]
    cards = "".join(
        f'<div class="risk-card"><b>可能误判</b>{esc(text)}</div>'
        for text in (items or defaults)
    )
    agent = agents.get("arbiter", {})
    return f"""
    <section class="screen" id="risks">
      <div class="chapter-head">
        <div class="chapter-no">07</div>
        <div>
          <div class="kicker">Arbiter Agent</div>
          <h2>反证与误判</h2>
          <p class="chapter-lead">可信的解释必须主动说明自己哪里可能错。这里把强证据观察、中等假说和娱乐性深读分开。</p>
        </div>
      </div>
      <div class="story-grid">
        <div>
          <div class="risk-grid">{cards}</div>
          <div class="panel" style="margin-top:18px">
            <div class="panel-title">结论分级</div>
            <p><b>强证据观察</b>：数据直接支持。<br><b>中等解释假说</b>：多条间接证据支持。<br><b>娱乐性深读</b>：精神分析、拉康、阴影、潜意识相关内容，只适合作为反思入口。</p>
          </div>
        </div>
        <div class="side">{render_agent_lens(["arbiter", "evidence"], agents)}</div>
      </div>
    </section>
    """


def roundtable_line(agent_id: str) -> str:
    lines = {
        "evidence": "我确认的是长期、稳定、高密度的阅读行为。",
        "intent": "我看到的是求知、升华、自我确认和意义追问的组合。",
        "freudian": "我看到愿望被转译成知识、系统和审美。",
        "jungian": "我看到人格面具与阴影之间的整合需求。",
        "lacanian": "我看到理想自我、他者凝视和缺失结构的隐喻。",
        "object_relations": "我看到亲密、边界和关系模式的线索。",
        "existential_hermeneutic": "我看到死亡、自由、孤独和意义问题。",
        "semiotic_language": "我看到语言留下的自我组织痕迹。",
    }
    return lines.get(agent_id, "我提供一种局部视角，等待仲裁整合。")


def render_roundtable(analysis: dict[str, Any], agents: dict[str, dict[str, Any]]) -> str:
    order = ["evidence", "intent", "freudian", "jungian", "lacanian", "object_relations", "existential_hermeneutic", "semiotic_language"]
    cards = []
    for agent_id in order:
        agent = agents.get(agent_id)
        if not agent:
            continue
        cards.append(
            f"""
            <div class="round-card" style="{esc(tone_style(agent))}">
              <div class="agent-title"><span class="avatar">{esc(avatar_text(agent))}</span><span>{esc(agent.get('name'))}</span></div>
              <p>{esc(roundtable_line(agent_id))}</p>
            </div>
            """
        )
    core = analysis.get("core_profile", {})
    return f"""
    <section class="screen" id="roundtable">
      <div class="chapter-head">
        <div class="chapter-no">08</div>
        <div>
          <div class="kicker">Final Roundtable</div>
          <h2>圆桌会议</h2>
          <p class="chapter-lead">所有理论镜头在这里汇合。每个 Agent 只保留自己的局部判断，最终由 Arbiter 合成一条更克制的画像。</p>
        </div>
      </div>
      <div class="roundtable">
        <div class="round-center">
          <div class="kicker">Arbiter</div>
          <h3>最终仲裁结论</h3>
          <p>{esc(core.get('one_liner', '你像是在用阅读建立一个可以容纳复杂经验的内部系统。'))}</p>
          <p><b>核心张力：</b>{esc(core.get('core_tension', '知识扩张与自我安放之间的张力。'))}</p>
          <p><b>当前课题：</b>{esc(core.get('life_task', '把大量输入推进到更清晰的自我叙事与行动选择。'))}</p>
        </div>
        <div class="round-grid">{''.join(cards)}</div>
      </div>
    </section>
    """


def render_safety(analysis: dict[str, Any]) -> str:
    safety = analysis.get("safety", {})
    notes = safety.get("risk_notes", [])
    note_html = "".join(f"<li>{esc(item)}</li>" for item in notes if item)
    return f"""
    <section class="screen" id="safety">
      <div class="chapter-head">
        <div class="chapter-no">09</div>
        <div>
          <div class="kicker">Safety & Sources</div>
          <h2>安全边界与来源</h2>
          <p class="chapter-lead">完整边界放在最后，不打断阅读体验，但它仍然是这个 skill 的一级功能。</p>
        </div>
      </div>
      <div class="footer-note">
        <h3>娱乐化声明</h3>
        <p>{esc(safety.get('disclaimer', '本报告仅供娱乐、自我观察和反思，不构成心理诊断、心理测评、治疗建议或专业咨询意见。'))}</p>
        <p>本报告不是心理测评，不是心理诊断，不能替代医生、咨询师或专业评估。深层分析均为象征性解释、精神分析式隐喻或娱乐性反思。</p>
        <ul>{note_html}</ul>
        <h3>素材与证据</h3>
        <p>Agent 人物目前以文字徽章呈现；如后续加入公开图片，应记录在 <code>assets/figures/credits.json</code>。证据来自用户授权的微信读书 API，展示时会截短、清理噪音并弱化私密内容。</p>
      </div>
    </section>
    """


def render(profile: dict[str, Any], analysis: dict[str, Any]) -> str:
    template = TEMPLATE.read_text(encoding="utf-8")
    agents = load_agents()
    evidence = evidence_lookup(profile)
    content = [
        render_cover(profile, analysis),
        render_map(agents),
    ]
    content.extend(render_chapter(chapter, profile, analysis, agents, evidence) for chapter in CHAPTERS)
    content.append(render_risks(analysis, agents))
    content.append(render_roundtable(analysis, agents))
    content.append(render_safety(analysis))
    html_text = template.replace("__TITLE__", esc(analysis.get("meta", {}).get("title", "书架里的另一个你")))
    html_text = html_text.replace("__CONTENT__", "\n".join(content))
    return html_text


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    profile = load_json(args.profile)
    analysis = load_json(args.analysis)
    html_text = render(profile, analysis)
    if "wrk-" in html_text:
        raise SystemExit("渲染结果疑似包含 WEREAD_API_KEY，已中止")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html_text, encoding="utf-8")
    print(f"HTML report written: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
