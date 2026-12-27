import importlib.util
import sys
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("check", Path(__file__).with_name("check.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.fixture
def run(monkeypatch, capfd):
    def python(code: str) -> list[str]:
        return [sys.executable, "-c", code]

    monkeypatch.setattr(
        check,
        "CHECKS",
        {"bad": python("print('理由'); raise SystemExit(3)"), "good": python("print('静かに')")},
    )

    def call(*ids: str) -> tuple[int, str]:
        monkeypatch.setattr(sys, "argv", ["check.py", *ids])
        return check.main(), capfd.readouterr().out

    return call


def test_failure_is_reported_and_the_rest_still_run(run):
    code, out = run()
    assert code == 1
    assert out.splitlines() == ["NG  bad", "理由", "OK  good"]


def test_only_the_given_checks_run(run):
    code, out = run("good")
    assert code == 0
    assert out.splitlines() == ["OK  good"]


def test_unknown_check_is_an_error(run):
    with pytest.raises(SystemExit) as e:
        run("nothing")
    assert e.value.code == 2


def test_missing_tool_is_a_failure_and_the_rest_still_run(run):
    check.CHECKS["bad"] = ["no-such-tool"]
    code, out = run()
    assert code == 1
    assert out.splitlines()[0] == "NG  bad"
    assert out.splitlines()[-1] == "OK  good"
