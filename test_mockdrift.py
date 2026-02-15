"""Tests for MockDrift core engine — 10 test cases."""
import os
import json
import tempfile
from mockdrift import MockScanner, MockUsage, Drift, check_drift, resolve, scan, drift_score, to_json

SAMPLE_PATCHES = (
    "from unittest.mock import patch\n"
    "@patch('os.path.join')\n"
    "def test_join(m):\n"
    "    m.return_value = '/fake'\n"
    "@patch('os.path.exists', autospec=True)\n"
    "def test_exists(m):\n"
    "    m.return_value = True\n"
)

SAMPLE_CTX = (
    "from unittest.mock import patch\n"
    "def test_ctx():\n"
    "    with patch('json.dumps') as m:\n"
    "        m.return_value = '{}'\n"
)


def test_scanner_finds_decorator_patches():
    mocks = MockScanner("test_ex.py", SAMPLE_PATCHES).scan()
    assert len(mocks) == 2
    assert mocks[0].target == "os.path.join"
    assert mocks[0].has_spec is False
    assert mocks[1].target == "os.path.exists"
    assert mocks[1].has_spec is True


def test_scanner_finds_context_manager_patch():
    mocks = MockScanner("test_ctx.py", SAMPLE_CTX).scan()
    assert len(mocks) == 1
    assert mocks[0].target == "json.dumps"


def test_resolve_stdlib():
    assert resolve("os.path.join") is not None
    assert callable(resolve("json.dumps"))


def test_resolve_nonexistent():
    assert resolve("totally.fake.module.func") is None
    assert resolve("single") is None


def test_drift_no_spec_warning():
    issues = check_drift(MockUsage("t.py", 1, "os.path.join", False))
    assert any(d.kind == "no_spec" for d in issues)


def test_drift_with_spec_no_warning():
    issues = check_drift(MockUsage("t.py", 1, "os.path.join", True))
    assert not any(d.kind == "no_spec" for d in issues)


def test_drift_unresolvable():
    issues = check_drift(MockUsage("t.py", 1, "no.such.module.fn", False))
    assert any(d.kind == "unresolvable" for d in issues)
    assert any(d.severity == "error" for d in issues)


def test_drift_score_calculation():
    drifts = [
        Drift("a.py", 1, "x", "no_spec", "m", "error"),
        Drift("a.py", 2, "x", "no_spec", "m", "warning"),
        Drift("a.py", 3, "x", "rt", "m", "info"),
    ]
    assert drift_score(drifts) == 14


def test_to_json_roundtrip():
    drifts = [Drift("a.py", 5, "x.y", "no_spec", "msg", "warning")]
    data = json.loads(to_json(drifts))
    assert len(data) == 1
    assert data[0]["kind"] == "no_spec"
    assert data[0]["line"] == 5


def test_scan_temp_directory():
    with tempfile.TemporaryDirectory() as tmpdir:
        fp = os.path.join(tmpdir, "test_mock_sample.py")
        with open(fp, "w") as f:
            f.write(
                "from unittest.mock import patch\n"
                "@patch('os.getcwd')\n"
                "def test_cwd(m): m.return_value = '/tmp'\n"
            )
        drifts = scan(tmpdir)
        assert len(drifts) > 0
        assert any(d.target == "os.getcwd" for d in drifts)
