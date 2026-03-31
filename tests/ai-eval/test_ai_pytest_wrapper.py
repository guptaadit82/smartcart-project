import subprocess
import sys
from pathlib import Path


def test_ai_eval_script_exit_zero():
    repo_root = Path(__file__).resolve().parents[2]
    script = repo_root / "tests" / "ai-eval" / "test_ai.py"

    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=repo_root,
        capture_output=True,
        text=True,
        timeout=300,
    )

    assert result.returncode == 0, (
        "AI eval script failed.\n\n"
        f"STDOUT:\n{result.stdout}\n\n"
        f"STDERR:\n{result.stderr}"
    )
