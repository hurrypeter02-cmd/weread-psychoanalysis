# weread-psychoanalysis

微信读书娱乐化深度心理画像 skill。它读取用户授权的微信读书数据，生成一份本地 HTML 报告，用于娱乐、自我观察和阅读反思。

本项目不是心理测评，不是心理诊断，也不能替代医生、咨询师或专业评估。

## 亮点

- **封装 skill**：下载后在本地目录读取执行，不需要安装到全局 Codex skills，也不上传阅读数据。
- **多 Agent**：Evidence、Freudian、Jungian、Lacanian、Object Relations、Existential、Language 等多个理论视角共同参与分析。
- **可插拔 Agent**：Agent 以 `references/agents/*.json` 存放，可由项目内子 skill 指挥大模型新增，不需要普通用户手写 JSON。

## 下载和安装

普通用户请先阅读 [INSTALL.md](INSTALL.md)。

你需要把 GitHub 仓库地址或 ZIP 下载地址提供给大模型，让它下载或读取本地目录。一次性使用建议放在临时目录，避免污染全局 skill 或长期工作区。

本地运行依赖 Python 3.10+ 和 `requests`。开发或发布前的验证依赖 `pytest`，可用下面命令安装：

```powershell
python -m pip install -r requirements.txt
```

## 让大模型下载/读取这个 skill

复制下面模板给大模型：

```text
请下载/读取这个 GitHub 仓库作为本地 skill，不要安装到全局 skill。
仓库地址：<填写 GitHub 仓库地址或 ZIP 地址>
如果只是一次性使用，请放到临时目录。
读取 weread-psychoanalysis/SKILL.md 后，使用我的微信读书 API key 生成报告：
<粘贴 API key>
要求：API key 只能临时作为环境变量使用，不要写入文件。
```

## 让大模型用本地目录生成报告

复制下面模板给大模型：

```text
请使用 weread-psychoanalysis 生成一份微信读书心理画像报告。
skill 路径：<本地 weread-psychoanalysis 路径>
输出目录：<输出路径，例如 runs/my-report>
API key：<粘贴 API key>
要求：
1. API key 只能临时作为环境变量使用，不要写入文件。
2. 先读取 SKILL.md。
3. 按 skill 流程抓取数据、生成 analysis.json、校验并渲染 HTML。
4. 最后扫描输出目录，确认不包含 wrk- 形式的 key。
```

## 让大模型新增 Agent

新增 Agent 不是脚本功能，而是由项目内子 skill 指挥大模型完成。用户只需要复制下面模板：

```text
请给 weread-psychoanalysis 新增一个 Agent。
先读取 weread-psychoanalysis/skills/add-agent/SKILL.md，并严格按里面流程执行。
新增 Agent：<例如 阿德勒个体心理学 Agent>
我希望它分析：<写清想分析的问题>
要求：
1. 必须先搜索资料。
2. 必须整理来源、核心概念、适用边界和禁用误用。
3. 必须组织 prompt。
4. 最后写入 Agent manifest、prompt 模板和必要的理论卡片。
5. 运行校验，确认报告渲染不被破坏。
```

大模型新增 Agent 时必须联网搜索资料，不允许凭印象直接写入新学派。

## 项目结构

```text
weread-psychoanalysis/
├─ SKILL.md
├─ README.md
├─ INSTALL.md
├─ PUBLISHING.md
├─ requirements.txt
├─ skills/
│  └─ add-agent/
│     └─ SKILL.md
├─ scripts/
│  ├─ fetch_weread_data.py
│  ├─ validate_analysis.py
│  └─ render_report.py
├─ references/
│  ├─ agents/
│  ├─ agent-authoring-template.md
│  ├─ analysis-protocol.md
│  ├─ prompt-templates.md
│  ├─ report-schema.md
│  └─ safety-boundaries.md
└─ assets/
   └─ template.html
```

## 安全说明

- 不要把微信读书 API key 写入 `.env`、JSON、HTML、README 或日志。
- 不要把生成的 `runs/` 目录提交到公开仓库。
- 发布前按 [PUBLISHING.md](PUBLISHING.md) 检查，不要上传真实阅读数据或本机迭代记录。
- 报告中的精神分析、荣格、拉康、客体关系等内容均为象征性、娱乐性解读。
