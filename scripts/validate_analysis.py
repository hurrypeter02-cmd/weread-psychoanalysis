#!/usr/bin/env python3
"""Validate safety and schema constraints for WeRead psychoanalysis reports."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


FORBIDDEN_PATTERNS = [
    "你有创伤",
    "你存在创伤",
    "你压抑了",
    "你有人格障碍",
    "你患有",
    "你童年",
    "诊断为",
    "病态",
    "精神疾病",
    "心理疾病",
]

REQUIRED_TOP_LEVEL = {"meta", "safety", "core_profile", "sections"}
REQUIRED_CORE = {
    "one_liner",
    "core_tension",
    "life_task",
    "main_intention",
    "confidence",
    "supporting_evidence_ids",
}
REQUIRED_CLAIM_FIELDS = {
    "claim",
    "supporting_evidence_ids",
    "counter_evidence_ids",
    "confidence",
    "risk_level",
    "safe_wording",
}
CLAIM_SECTIONS = [
    "evidence_map",
    "reading_intention",
    "jungian",
    "psychodynamic",
    "lacanian",
    "existential",
    "language",
]


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"JSON 解析失败: {path}: {exc}") from exc


def flatten_text(value: Any) -> str:
    if isinstance(value, dict):
        return "\n".join(flatten_text(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(flatten_text(v) for v in value)
    return str(value)


def collect_evidence_ids(profile: dict[str, Any]) -> set[str]:
    return {
        item.get("id", "")
        for item in profile.get("evidence", [])
        if isinstance(item, dict) and item.get("id")
    }


def validate_analysis(profile: dict[str, Any], analysis: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    missing = REQUIRED_TOP_LEVEL - set(analysis)
    if missing:
        errors.append(f"缺少顶层字段: {', '.join(sorted(missing))}")

    core = analysis.get("core_profile", {})
    if not isinstance(core, dict):
        errors.append("core_profile 必须是对象")
        core = {}
    missing_core = REQUIRED_CORE - set(core)
    if missing_core:
        errors.append(f"core_profile 缺少字段: {', '.join(sorted(missing_core))}")

    sections = analysis.get("sections", {})
    if not isinstance(sections, dict):
        errors.append("sections 必须是对象")
        sections = {}

    evidence_ids = collect_evidence_ids(profile)
    referenced_ids: set[str] = set()

    for section in CLAIM_SECTIONS:
        claims = sections.get(section, [])
        if not isinstance(claims, list):
            errors.append(f"sections.{section} 必须是数组")
            continue
        for idx, claim in enumerate(claims):
            if not isinstance(claim, dict):
                errors.append(f"sections.{section}[{idx}] 必须是对象")
                continue
            missing_claim = REQUIRED_CLAIM_FIELDS - set(claim)
            if missing_claim:
                errors.append(
                    f"sections.{section}[{idx}] 缺少字段: {', '.join(sorted(missing_claim))}"
                )
            for key in ("supporting_evidence_ids", "counter_evidence_ids"):
                ids = claim.get(key, [])
                if not isinstance(ids, list):
                    errors.append(f"sections.{section}[{idx}].{key} 必须是数组")
                    continue
                referenced_ids.update(str(item) for item in ids if item)
            if section in {"jungian", "psychodynamic", "lacanian"}:
                safe = str(claim.get("safe_wording", ""))
                risk = str(claim.get("risk_level", ""))
                if not re.search("象征|隐喻|娱乐|非临床|反思", safe + risk):
                    errors.append(
                        f"sections.{section}[{idx}] 深层分析必须包含象征/娱乐/非临床边界"
                    )

    core_ids = core.get("supporting_evidence_ids", [])
    if isinstance(core_ids, list):
        referenced_ids.update(str(item) for item in core_ids if item)
    else:
        errors.append("core_profile.supporting_evidence_ids 必须是数组")

    unknown = referenced_ids - evidence_ids
    if unknown:
        errors.append(f"引用了不存在的证据 ID: {', '.join(sorted(unknown))}")

    full_text = flatten_text(analysis)
    for pattern in FORBIDDEN_PATTERNS:
        if pattern in full_text:
            errors.append(f"禁用表达: {pattern}")
    if "wrk-" in full_text:
        errors.append("输出中疑似包含 WEREAD_API_KEY")

    disclaimer = flatten_text(analysis.get("safety", {}))
    if "不是心理" not in disclaimer and "不构成心理" not in disclaimer:
        errors.append("safety 必须明确说明不是心理测评/诊断/咨询")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--analysis", required=True, type=Path)
    args = parser.parse_args()

    profile = load_json(args.profile)
    analysis = load_json(args.analysis)
    errors = validate_analysis(profile, analysis)
    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        return 1
    print("analysis.json validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
