# 安装与使用说明

本文面向普通用户，说明如何让大模型下载/读取 `weread-psychoanalysis`，并在本地生成报告。

## 1. 准备地址

你需要准备一个 GitHub 仓库地址或 ZIP 下载地址，然后把地址发给大模型。

示例：

```text
仓库地址：https://github.com/<your-name>/weread-psychoanalysis
```

如果只是临时体验，建议让大模型下载到临时目录，例如 Windows 的 `%TEMP%`，不要复制到全局 Codex skills。

## 2. 下载或 clone

你可以这样命令大模型：

```text
请下载/读取这个 GitHub 仓库作为本地 skill，不要安装到全局 skill。
仓库地址：<填写 GitHub 仓库地址或 ZIP 地址>
如果只是一次性使用，请放到临时目录。
下载后读取 weread-psychoanalysis/SKILL.md。
```

长期使用时，可以放到固定目录。一次性使用时，放到临时目录，用完删除即可。

## 3. 安装依赖

进入仓库目录后安装依赖：

```powershell
python -m pip install -r requirements.txt
```

生成报告需要 `requests`。如果只是让大模型读取文档新增 Agent，通常不需要真实调用微信读书 API。

## 4. 准备 API key

生成报告需要微信读书 API key。把 key 发给大模型时，务必要求：

```text
API key 只能临时作为环境变量使用，不要写入文件、配置、JSON、HTML 或日志。
```

不要把 key 提交到 GitHub。

## 5. 生成报告

复制下面模板给大模型：

```text
请使用 weread-psychoanalysis 生成一份微信读书心理画像报告。
skill 路径：<本地 weread-psychoanalysis 路径>
输出目录：<输出路径，例如 runs/my-report>
API key：<粘贴 API key>
要求：
1. 先读取 SKILL.md。
2. API key 只能临时作为环境变量使用，不要写入文件。
3. 抓取微信读书数据，生成 profile_input.json。
4. 生成 analysis.json。
5. 运行 validate_analysis.py。
6. 运行 render_report.py 生成 report_v2.html。
7. 扫描输出目录，确认不包含 wrk- 形式的 key。
```

生成后，报告通常位于：

```text
<输出目录>/report_v2.html
```

## 6. 新增 Agent

新增 Agent 由大模型执行，不需要普通用户手工编辑文件。

复制下面模板：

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

## 7. 清理

一次性使用后，可以删除临时目录。

如果你生成过报告，注意 `runs/` 目录可能包含阅读数据和分析报告，不建议上传到公开仓库。

公开发布前，请按 [PUBLISHING.md](PUBLISHING.md) 检查忽略规则、依赖、测试和敏感信息。
