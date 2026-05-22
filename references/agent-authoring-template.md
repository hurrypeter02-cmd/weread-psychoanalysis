# 新增 Agent 资料与 Prompt 模板

本模板给大模型使用。新增 Agent 前必须先搜索资料，再填写这些内容，最后写入正式文件。

## Research Notes 模板

保存到：

```text
references/theory-cards/<agent-id>.md
```

内容：

```markdown
# <Agent 名称> 理论卡片

## 理论概述

<用 2-4 段说明理论来源、基本问题意识和适用范围。>

## 代表人物

- <人物>：<与本 Agent 相关的贡献>

## 核心概念

- <概念>：<说明>

## 微信读书可观察证据

- 书架主题：
- 完读/未读结构：
- 划线和想法：
- 公开/私密差异：
- 语言特征：

## 反证和替代解释

- <哪些数据会削弱该解释>
- <哪些情况可能只是平台推荐、职业需求或阶段兴趣>

## 禁止误用

- 不得诊断。
- 不得推断具体童年经历。
- 不得把单本书或缺席主题解释成确定心理事实。

## 推荐安全表达

- “这可以作为一种象征性解读。”
- “这更适合作为反思入口。”
- “从阅读材料看，存在一种解释可能。”

## 参考来源

- <标题>：<URL>
```

## Agent Manifest 模板

保存到：

```text
references/agents/<agent-id>.json
```

内容：

```json
{
  "id": "<agent_id>",
  "name": "<Agent Name>",
  "school": "<学派或理论>",
  "role": "<这个 Agent 只负责分析什么>",
  "chapter_hooks": ["<chapter_hook>", "roundtable"],
  "representatives": [
    {"name": "<代表人物>", "role": "<贡献或关键词>"}
  ],
  "keywords": ["<关键词1>", "<关键词2>", "<关键词3>"],
  "visual_tone": "green",
  "portrait": "",
  "quote": {
    "text": "<短引语或理论概括>",
    "source": "<来源说明；如果不是原文直引，必须写明是通俗化概括>"
  },
  "safety_tags": ["象征性解读", "娱乐性反思", "非临床"]
}
```

## Prompt 模板

追加到：

```text
references/prompt-templates.md
```

内容：

```markdown
## <Agent Name>

任务：<说明该 Agent 的分析任务。>

输入：

- `profile_input.json`
- 证据账本
- 已有 Agent 结论
- `<agent-id>` 理论卡片

分析维度：

- <维度 1>
- <维度 2>
- <维度 3>

输出：

只输出 `sections.<section_name>` 兼容的 JSON 条目，每条包含：

- `claim`
- `supporting_evidence_ids`
- `counter_evidence_ids`
- `confidence`
- `risk_level`
- `safe_wording`

证据要求：

- 每条结论至少引用 1 条存在的 evidence id。
- 没有用户原文支持时，深层解释必须降权。

反证机制：

- <该理论最容易误判什么>
- <哪些证据会削弱该解释>

安全边界：

- 不做心理诊断。
- 不把象征性解读写成事实。
- 不推断具体创伤或童年经历。
- `safe_wording` 必须包含“象征/隐喻/娱乐/非临床/反思”之一。
```

## 可用 chapter_hooks

- `shelf_profile`
- `reading_desire`
- `personality_tension`
- `deep_metaphor`
- `existential_questions`
- `language_fingerprint`
- `misread_risks`
- `roundtable`
