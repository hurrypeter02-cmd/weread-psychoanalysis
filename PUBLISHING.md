# GitHub 发布检查清单

发布前只上传源码、文档、模板和测试数据，不上传任何真实微信读书数据。

## 必须排除

- `runs/`
- `raw/`
- `.env`、`.env.*`
- `.pytest_cache/`
- `__pycache__/`
- `ENHANCEMENT_LOG.md`
- 任何包含 `wrk-` 的文件
- 生成的 `report.html`、`report_v2.html`

## 建议上传

- `SKILL.md`
- `README.md`
- `INSTALL.md`
- `PUBLISHING.md`
- `.gitignore`
- `.gitattributes`
- `requirements.txt`
- `scripts/`
- `references/`
- `skills/`
- `assets/`
- `tests/`

## 发布前验证

```powershell
python -m pip install -r requirements.txt
python -m pytest tests -q
python scripts/validate_analysis.py --profile tests/fixtures/sample_profile_input.json --analysis tests/fixtures/sample_analysis.json
python scripts/render_report.py --profile tests/fixtures/sample_profile_input.json --analysis tests/fixtures/sample_analysis.json --output .pytest-tmp/report.html
```

再扫描敏感信息：

```powershell
Get-ChildItem -Recurse -File | Select-String -Pattern 'wrk-'
```

如果有命中，先确认是不是测试断言或安全规则；真实 API key 不得出现在仓库里。
