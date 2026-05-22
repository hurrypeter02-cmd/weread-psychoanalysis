---
name: weread-psychoanalysis
description: Use when explicitly asked to use the local weread-psychoanalysis skill or this directory to generate an entertainment-oriented, non-diagnostic psychological profile from WeRead API data.
---

# 微信读书娱乐化深度心理画像

## 定位

使用这个本地可插拔 skill，从微信读书 API 数据生成 HTML 心理画像报告。报告只用于娱乐、自我观察和反思，不是心理测评、心理诊断、咨询建议或医学意见。

不要自动安装这个 skill 到全局目录。只有用户明确指定本目录或明确要求使用 `weread-psychoanalysis` 时才读取和执行。

## 快速流程

1. 确认 `WEREAD_API_KEY` 存在于环境变量；不要把 key 写入文件。
2. 运行 `python scripts/fetch_weread_data.py --output runs/<timestamp>` 抓取数据。
3. 读取 `references/analysis-protocol.md`、`references/evidence-codebook.md`、`references/prompt-templates.md`、`references/safety-boundaries.md`。
4. 读取 `references/agents/*.json`，确认本次启用的可插拔 Agent。
5. 按章节驱动的轻量 Multi-Agent 流程生成 `runs/<timestamp>/analysis.json`。
6. 运行 `python scripts/validate_analysis.py --profile runs/<timestamp>/profile_input.json --analysis runs/<timestamp>/analysis.json`。
7. 运行 `python scripts/render_report.py --profile runs/<timestamp>/profile_input.json --analysis runs/<timestamp>/analysis.json --output runs/<timestamp>/report.html`。
8. 检查 HTML 不含 `wrk-`，并告知用户报告路径。

如果只是重新设计报告界面，可复用已有 `profile_input.json` 和 `analysis.json` 渲染 `report_v2.html`，不要重新调用微信读书 API。

## GitHub 使用方式

这个目录可以作为 GitHub 仓库根目录发布。用户可以下载或 clone 后，让大模型读取本地 `SKILL.md` 执行。一次性使用时，建议下载到临时目录；不要默认复制到全局 Codex skills。

面向普通用户的说明见：

- `README.md`
- `INSTALL.md`

## 可插拔 Agent

分析 Agent 与 skill 主流程解耦。每个 Agent 是 `references/agents/*.json` 下的一个 manifest。新增 Agent 时优先新增 manifest 和提示词，不改渲染器。

manifest 字段：

- `id`：稳定标识。
- `name`：报告中显示的 Agent 名称。
- `school`：理论学派或流程角色。
- `role`：该 Agent 只负责看的问题。
- `representatives`：代表人物或流程角色。
- `keywords`：理论关键词。
- `chapter_hooks`：参与章节，例如 `reading_desire`、`personality_tension`、`roundtable`。
- `quote`：短引语或理论概括，必须有来源说明。
- `safety_tags`：安全边界标签。

## 新增 Agent

新增 Agent 不是命令行脚本功能，而是由项目内子 skill 指挥大模型完成。

当用户要求“新增 Agent / 加一个某学派 Agent / 扩展理论分析视角”时，必须读取：

```text
skills/add-agent/SKILL.md
```

然后严格按该子 skill 执行：

1. 读取现有 Agent、prompt、协议和 schema。
2. 联网搜索资料，优先可靠来源。
3. 结构化整理理论卡片。
4. 组织该 Agent 的 prompt。
5. 写入 `references/agents/<agent-id>.json`。
6. 必要时更新 `references/prompt-templates.md`、`references/analysis-protocol.md`、`references/theory-cards/`。
7. 运行验证。

禁止凭印象直接新增 Agent。

## Multi-Agent 角色

所有 Agent 都输出结构化 JSON 片段，不直接写最终报告。最终报告由 Arbiter Agent 和渲染器按故事章节整合。

| Agent | 只负责 |
|---|---|
| Evidence Agent | 整理证据账本，不做人格解释 |
| Intent Agent | 阅读意图、人生课题、心理需求 |
| Freudian Agent | 愿望、恐惧、防御、升华、重复 |
| Jungian Agent | 原型、persona-shadow、个体化方向 |
| Lacanian Agent | 理想自我、他者凝视、缺失、能指链 |
| Object Relations Agent | 亲密、依恋、内在客体、分离与依赖 |
| Existential-Hermeneutic Agent | 死亡、自由、孤独、意义、叙事身份 |
| Language / Semiotic Agent | 笔记语言、情绪、代词、否定、比喻、抽象度 |
| Arbiter Agent | 合并冲突、降权弱证据、生成最终 `analysis.json` |

## 报告叙事结构

HTML 使用长页分屏，每个章节像一页杂志。固定顺序：

1. 封面
2. 导读页
3. 书架轮廓
4. 阅读欲望
5. 人格张力
6. 深层隐喻
7. 存在问题
8. 语言指纹
9. 反证与误判
10. 圆桌会议
11. 安全边界与来源

多 Agent 只在相关章节局部展示，最后在“圆桌会议”汇总。不要把整份报告写成学派罗列。

## 安全边界

安全边界必须贯穿分析流程，并在报告底部完整展示；首屏只保留轻量娱乐提示，避免报告显得像临床评估。

- 使用“娱乐化心理画像”“象征性解读”“自我反思入口”等表达。
- 禁止输出心理疾病诊断、人格障碍判断、医学建议。
- 禁止把“创伤、压抑、童年经验、潜意识欲望”写成确定事实。
- 每条核心结论必须包含证据、反证或其他解释、置信度。
- 深层精神分析、拉康、阴影、潜意识相关内容默认标记为 `playful_speculation`，除非有用户原文直接支持。

## 资源

- `scripts/fetch_weread_data.py`：抓取微信读书数据，输出原始响应和规范化画像输入。
- `scripts/validate_analysis.py`：校验 `analysis.json` 的安全边界和字段契约。
- `scripts/render_report.py`：把 `profile_input.json`、`analysis.json` 与 Agent manifest 渲染为 HTML。
- `references/agents/`：可插拔 Agent manifest。
- `skills/add-agent/SKILL.md`：给大模型使用的新增 Agent 指挥 skill。
- `references/agent-authoring-template.md`：新增 Agent 的理论卡片、manifest 和 prompt 模板。
- `references/analysis-protocol.md`：完整分析管线。
- `references/evidence-codebook.md`：证据、主题、意图、语言编码。
- `references/prompt-templates.md`：多角色提示词模板。
- `references/report-schema.md`：`analysis.json` 结构。
- `references/safety-boundaries.md`：禁用表达与降级规则。
- `references/theory-cards/`：轻量理论卡片。
- `references/case-patterns/`：案例模式卡片。
- `assets/template.html`：HTML 模板。
- `assets/figures/credits.json`：人物图片与素材来源记录。

## 输出要求

HTML 报告必须按故事推进：`书架轮廓 -> 阅读欲望 -> 人格张力 -> 深层隐喻 -> 存在问题 -> 语言指纹 -> 反证与误判 -> 安全边界`，并在安全边界前加入“圆桌会议”。

支持证据要展示为中文摘要或精选短句。裸 `ev_xxx` 只能作为小号溯源信息，不作为主体内容。

## 常见错误

- 不要把该 skill 复制到 `C:\Users\panda\.codex\skills`。
- 不要把微信读书 API key 写入 `.env`、HTML、JSON 或日志。
- 不要跳过 `validate_analysis.py`。
- 不要让单个理论 Agent 独占最终结论；必须由 Arbiter Agent 降权和整合。
- 不要把缺席主题直接解释为压抑，只能作为弱假说或误判风险。
- 不要把 Agent 写死在正文中；优先通过 `references/agents/*.json` 插拔。
- 新增 Agent 时不要直接手写猜测内容；必须使用 `skills/add-agent/SKILL.md` 并先搜索资料。
