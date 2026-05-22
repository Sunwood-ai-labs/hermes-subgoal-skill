#!/usr/bin/env python3
"""Static regression checks for the hermes-subgoal wrapper.

These tests avoid invoking real Hermes or Z.ai. They protect the wrapper
against the specific failure mode where `hermes chat` can hang forever because
only the outer loop has a timeout.
"""

from pathlib import Path
import subprocess
import sys
import tempfile


SCRIPT = Path(__file__).with_name("hermes-subgoal")


def test_bash_syntax() -> None:
    subprocess.run(["bash", "-n", str(SCRIPT)], check=True)


def test_inner_hermes_call_has_deadline_watchdog() -> None:
    text = SCRIPT.read_text(encoding="utf-8")
    assert "run_with_deadline()" in text
    assert "kill -KILL" in text
    assert "run_with_deadline \"$turn_deadline\"" in text


def test_transient_failures_are_retried() -> None:
    text = SCRIPT.read_text(encoding="utf-8")
    assert "--retries" in text
    assert "--retry-delay" in text
    assert "--turn-timeout" in text
    assert "is_transient_failure()" in text
    assert "retrying" in text


def test_hanging_hermes_is_killed_and_retried() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        attempts = tmp_path / "attempts"
        fake_hermes = tmp_path / "hermes"
        fake_hermes.write_text(
            "#!/usr/bin/env bash\n"
            f"echo attempt >> {attempts}\n"
            "sleep 5\n",
            encoding="utf-8",
        )
        fake_hermes.chmod(0o755)

        env = {"PATH": f"{tmp}:{Path('/usr/bin')}:{Path('/bin')}"}
        result = subprocess.run(
            [
                str(SCRIPT),
                "--goal",
                "test mission",
                "--timeout",
                "8",
                "--turn-timeout",
                "1",
                "--retries",
                "1",
                "--retry-delay",
                "0",
            ],
            env=env,
            text=True,
            capture_output=True,
            timeout=12,
            check=False,
        )

        assert result.returncode == 124
        assert attempts.read_text(encoding="utf-8").count("attempt") == 2
        assert "retrying" in result.stderr
        assert "exceeded 1s" in result.stderr


def test_429_failure_is_retried() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        attempts = tmp_path / "attempts"
        fake_hermes = tmp_path / "hermes"
        fake_hermes.write_text(
            "#!/usr/bin/env bash\n"
            f"echo attempt >> {attempts}\n"
            "echo 'credential exhausted (status=429)' >&2\n"
            "exit 1\n",
            encoding="utf-8",
        )
        fake_hermes.chmod(0o755)

        env = {"PATH": f"{tmp}:/usr/bin:/bin"}
        result = subprocess.run(
            [
                str(SCRIPT),
                "--goal",
                "test mission",
                "--timeout",
                "8",
                "--turn-timeout",
                "3",
                "--retries",
                "1",
                "--retry-delay",
                "0",
            ],
            env=env,
            text=True,
            capture_output=True,
            timeout=12,
            check=False,
        )

        assert result.returncode == 1
        assert attempts.read_text(encoding="utf-8").count("attempt") == 2
        assert "credential exhausted (status=429)" in result.stderr
        assert "retrying" in result.stderr


def main() -> int:
    tests = [
        test_bash_syntax,
        test_inner_hermes_call_has_deadline_watchdog,
        test_transient_failures_are_retried,
        test_hanging_hermes_is_killed_and_retried,
        test_429_failure_is_retried,
    ]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as exc:
            failures += 1
            print(f"FAIL {test.__name__}: {exc}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
