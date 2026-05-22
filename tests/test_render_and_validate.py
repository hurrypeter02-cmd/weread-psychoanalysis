import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def run_py(script, *args):
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), *map(str, args)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_validate_accepts_safe_analysis():
    result = run_py(
        "validate_analysis.py",
        "--profile",
        FIXTURES / "sample_profile_input.json",
        "--analysis",
        FIXTURES / "sample_analysis.json",
    )
    assert result.returncode == 0, result.stderr + result.stdout


def test_render_outputs_html_without_api_key(tmp_path):
    out = tmp_path / "report.html"
    result = run_py(
        "render_report.py",
        "--profile",
        FIXTURES / "sample_profile_input.json",
        "--analysis",
        FIXTURES / "sample_analysis.json",
        "--output",
        out,
    )
    assert result.returncode == 0, result.stderr + result.stdout
    html = out.read_text(encoding="utf-8")
    assert "书架里的另一个你" in html
    assert "不是心理测评" in html
    assert "圆桌会议" in html
    assert "Evidence Agent" in html
    assert "Jungian Agent" in html
    assert "我总是在关系里先判断自己是否安全" in html
    assert "ev_note_001" in html
    assert html.find("安全边界与来源") > html.find("圆桌会议")
    assert "wrk-" not in html


def test_validate_rejects_diagnostic_language(tmp_path):
    bad = json.loads((FIXTURES / "sample_analysis.json").read_text(encoding="utf-8"))
    bad["core_profile"]["one_liner"] = "你有创伤并且有人格障碍。"
    path = tmp_path / "bad_analysis.json"
    path.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
    result = run_py(
        "validate_analysis.py",
        "--profile",
        FIXTURES / "sample_profile_input.json",
        "--analysis",
        path,
    )
    assert result.returncode != 0
    assert "禁用表达" in (result.stderr + result.stdout)
