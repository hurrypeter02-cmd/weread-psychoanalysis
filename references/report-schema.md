# analysis.json 结构

`analysis.json` 必须是 UTF-8 JSON，顶层字段如下：

```json
{
  "meta": {
    "title": "书架里的另一个你",
    "positioning": "基于微信读书数据的娱乐化心理画像与自我反思报告，不是心理测评、诊断或专业咨询意见。"
  },
  "safety": {
    "disclaimer": "本报告仅供娱乐、自我观察和反思，不构成心理诊断或咨询建议。",
    "risk_notes": []
  },
  "core_profile": {
    "one_liner": "",
    "core_tension": "",
    "life_task": "",
    "main_intention": "",
    "confidence": "high|medium|low",
    "supporting_evidence_ids": []
  },
  "sections": {
    "evidence_map": [],
    "reading_intention": [],
    "jungian": [],
    "psychodynamic": [],
    "lacanian": [],
    "existential": [],
    "language": [],
    "counter_evidence": [],
    "recommendations": []
  }
}
```

每个分析条目结构：

```json
{
  "claim": "",
  "supporting_evidence_ids": [],
  "counter_evidence_ids": [],
  "confidence": "high|medium|low",
  "risk_level": "strong_observation|moderate_hypothesis|playful_speculation",
  "safe_wording": ""
}
```

## V2 可选扩展

新版 HTML 可以读取可选字段，但必须兼容没有这些字段的旧版分析：

```json
{
  "narrative": {
    "opening_scene": "",
    "central_thesis": "",
    "chapter_leads": {
      "shelf_profile": "",
      "reading_desire": "",
      "personality_tension": "",
      "deep_metaphor": "",
      "existential_questions": "",
      "language_fingerprint": "",
      "misread_risks": "",
      "roundtable": ""
    },
    "closing_reflection": ""
  },
  "roundtable": {
    "shared_conclusions": [],
    "disagreements": [],
    "agent_lines": {},
    "arbiter_summary": ""
  }
}
```

## Agent manifest 结构

Agent 不写死在报告逻辑中，而是由 `references/agents/*.json` 提供：

```json
{
  "id": "jungian",
  "name": "Jungian Agent",
  "school": "分析心理学",
  "role": "分析人格面具、阴影、原型和个体化方向。",
  "chapter_hooks": ["personality_tension", "roundtable"],
  "representatives": [
    {"name": "卡尔·荣格", "role": "原型、阴影、个体化"}
  ],
  "keywords": ["人格面具", "阴影", "原型", "个体化"],
  "visual_tone": "amber",
  "portrait": "",
  "quote": {
    "text": "短引语或理论概括",
    "source": "来源说明"
  },
  "safety_tags": ["象征性解读", "娱乐性深读", "非人格定论"]
}
```

新增 Agent 时，大模型必须先执行 `skills/add-agent/SKILL.md`，并使用 `references/agent-authoring-template.md` 组织资料、manifest 和 prompt。不要凭印象直接写 JSON。

## 约束

- 所有 evidence id 必须存在于 `profile_input.json.evidence`。
- `jungian`、`psychodynamic`、`lacanian` 的 `safe_wording` 必须包含娱乐、象征、隐喻、非临床或反思边界。
- 不得包含 `wrk-`。
- 不得包含 `safety-boundaries.md` 中的禁用表达。
- HTML 中裸证据 ID 只能作为小号溯源信息，不能作为主要证据展示。
