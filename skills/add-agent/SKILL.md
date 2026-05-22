---
name: weread-psychoanalysis-add-agent
description: Use when adding, extending, or modifying analysis agents for the local weread-psychoanalysis project.
---

# weread-psychoanalysis 新增 Agent 指挥 Skill

## 定位

这个 skill 专门给大模型使用，用来给 `weread-psychoanalysis` 新增分析 Agent。用户只需要说明想加什么 Agent；大模型必须负责搜索资料、整理理论、组织 prompt、写入文件并验证。

不要把新增 Agent 做成脚本命令。不要让普通用户手工编辑 JSON。

## 触发条件

当用户说以下类似需求时，使用本 skill：

- 新增 Agent
- 加一个某学派 Agent
- 扩展一个理论 Agent
- 给这个心理画像 skill 加一个新的分析视角
- 加阿德勒、克莱因、认知行为、女性主义、叙事治疗等 Agent

## 强制流程

### 1. 读取项目上下文

先读取这些文件：

- `SKILL.md`
- `references/agents/*.json`
- `references/agent-authoring-template.md`
- `references/prompt-templates.md`
- `references/analysis-protocol.md`
- `references/report-schema.md`
- `references/safety-boundaries.md`
- `scripts/render_report.py`

确认现有 Agent ID，避免重复命名。

### 2. 向用户补齐必要信息

如果用户没有说明清楚，最多问 3 个问题：

- 新 Agent 的理论/学派是什么？
- 希望它分析微信读书数据中的什么问题？
- 它应该出现在哪些章节，或只参加圆桌会议？

不要问能通过搜索或项目文件确认的问题。

### 3. 强制搜索资料

新增 Agent 前必须联网搜索资料。优先使用：

- 原典或代表人物著作介绍
- 大学、博物馆、出版社、学术百科
- 可靠心理学、哲学、精神分析资料

至少整理 3 个来源。不要凭印象直接新增 Agent。

搜索目标：

- 理论来源
- 代表人物
- 核心概念
- 可用于阅读数据分析的观察维度
- 该理论不适合推断什么
- 安全边界和误用风险

### 4. 结构化 research notes

新增或更新对应理论卡片，优先写入：

```text
references/theory-cards/<agent-id>.md
```

必须包含：

- 理论概述
- 代表人物
- 核心概念
- 微信读书可观察证据
- 反证和替代解释
- 禁止误用
- 推荐安全表达
- 参考来源链接

### 5. 写 Agent manifest

新增：

```text
references/agents/<agent-id>.json
```

必须包含这些字段：

- `id`
- `name`
- `school`
- `role`
- `chapter_hooks`
- `representatives`
- `keywords`
- `visual_tone`
- `portrait`
- `quote`
- `safety_tags`

`id` 使用小写英文、数字和下划线。不要使用空格和中文。

### 6. 组织 prompt

更新：

```text
references/prompt-templates.md
```

新增该 Agent 的 prompt，必须包含：

- 任务
- 输入
- 分析维度
- 输出 JSON 约束
- 证据要求
- 反证机制
- 安全边界
- 禁用表达

深层心理、创伤、潜意识、童年经验相关内容必须默认降权为 `playful_speculation`。

### 7. 必要时更新协议和 schema

如果新 Agent 需要新章节或新 section，才更新：

- `references/analysis-protocol.md`
- `references/report-schema.md`
- `scripts/render_report.py`

如果只是新增理论视角，优先不要改渲染器。

### 8. 验证

必须执行：

- 检查新 JSON 可解析。
- 运行 `validate_analysis.py` 验证现有样例或已有 run。
- 运行 `render_report.py` 确认报告仍可生成。
- 扫描输出，不得包含 `wrk-` 或禁用诊断表达。

如果修改了根 `SKILL.md`，运行 skill quick validate。

## 禁止事项

- 禁止不搜索资料就新增 Agent。
- 禁止把理论结论写成事实判断。
- 禁止新增诊断型 Agent。
- 禁止写“你有创伤”“你压抑了”“你有人格障碍”“诊断为”。
- 禁止把缺席主题直接解释为压抑。
- 禁止把 API key 写入任何文件。

## 完成汇报

最终回复用户时说明：

- 新增 Agent ID 和名称。
- 使用的主要来源。
- 修改了哪些文件。
- 如何验证。
- 该 Agent 的安全边界。
