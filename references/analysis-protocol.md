# 分析协议

## 核心原则

把微信读书数据当成阅读行为线索，而不是心理事实。每条解释必须走完整链路：

`证据 -> 编码 -> Agent 假说 -> 反证/其他解释 -> 置信度 -> Arbiter 降权 -> 安全表达`

报告写成一条故事线，而不是学派列表：

`书架轮廓 -> 阅读欲望 -> 人格张力 -> 深层隐喻 -> 存在问题 -> 语言指纹 -> 反证与误判 -> 圆桌会议 -> 安全边界`

## 执行步骤

1. 读取 `profile_input.json`，先只整理证据，不解释。
2. 读取 `references/agents/*.json`，确定本次启用的可插拔 Agent。
3. 把证据分成三档：
   - 强证据：用户笔记原文、明确阅读行为、明确私密/公开状态。
   - 中证据：书架分类、作者偏好、阅读时段、完读率。
   - 弱证据：缺席主题、未读书、单本书孤立信号。
4. 用 `evidence-codebook.md` 做主题、意图、语言编码。
5. 按章节调用 Agent：
   - 书架轮廓：Evidence Agent。
   - 阅读欲望：Intent Agent + Freudian Agent。
   - 人格张力：Jungian Agent。
   - 深层隐喻：Lacanian Agent + Object Relations Agent + Freudian Agent。
   - 存在问题：Existential-Hermeneutic Agent。
   - 语言指纹：Language / Semiotic Agent。
   - 反证与误判、圆桌会议：Arbiter Agent。
6. Arbiter Agent 合并所有片段，生成最终 `analysis.json`。
7. 运行 `validate_analysis.py`。失败就修改 `analysis.json`，不要绕过校验。
8. 运行 `render_report.py` 生成 HTML。

## 新增 Agent 流程

新增 Agent 不由普通用户手工编辑，也不通过脚本自动生成。用户只需要说明想新增什么 Agent；大模型必须先读取：

```text
skills/add-agent/SKILL.md
```

然后执行该子 skill 的强制流程。

新增 Agent 前必须联网搜索资料，至少整理 3 个可靠来源。不得凭印象新增学派或理论视角。

新增 Agent 的最小交付：

- `references/agents/<agent-id>.json`
- `references/theory-cards/<agent-id>.md`
- `references/prompt-templates.md` 中的新 Agent prompt
- 必要时更新本协议或 schema
- 验证记录

## Agent 输出规则

每个 Agent 的每条结论必须包含：

```json
{
  "claim": "简短判断",
  "supporting_evidence_ids": ["ev_xxx"],
  "counter_evidence_ids": [],
  "confidence": "high|medium|low",
  "risk_level": "strong_observation|moderate_hypothesis|playful_speculation",
  "safe_wording": "安全表达版本"
}
```

## 可选 V2 字段

为了增强故事感，`analysis.json` 可以额外包含：

```json
{
  "narrative": {
    "opening_scene": "",
    "central_thesis": "",
    "chapter_leads": {},
    "closing_reflection": ""
  },
  "roundtable": {
    "shared_conclusions": [],
    "disagreements": [],
    "arbiter_summary": ""
  }
}
```

V2 字段是可选增强；渲染器必须兼容旧版 `sections`。

## 仲裁规则

- 如果两个 Agent 结论冲突，保留冲突并写成张力，不要强行二选一。
- 如果只有弱证据，降级为娱乐性推测。
- 如果结论涉及创伤、压抑、潜意识、童年经验，默认 `confidence=low` 和 `risk_level=playful_speculation`。
- 如果没有用户原文支持，不要写“你内心深处一定……”
- 核心画像只采用至少两条证据支持的结论。
- Agent 代表人物只用于解释理论视角，不作为权威背书。
- 新增 Agent 必须包含安全边界、反证机制和禁止误用说明。

## 报告语气

可以深、锐利、有启发，但必须让读者知道这是一种解释性游戏。多用“可能”“像是”“可以作为反思入口”，少用“说明”“证明”“揭示真相”。

支持证据在 HTML 中要展示中文摘要或精选短句，证据 ID 只作为小号溯源，不作为主视觉。
