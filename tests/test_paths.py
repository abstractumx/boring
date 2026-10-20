"""Regression tests for G-01: both halves of the system must share ONE inbox."""

from pathlib import Path

from kitchen import paths
from kitchen.paths import INBOX_DIR, PIZZAFORGE_DIR, REPO_ROOT, resolve_pizza_dir


def test_repo_root_is_this_repo():
    assert (REPO_ROOT / ".claude" / "config.yaml").is_file()
    assert (REPO_ROOT / "pyproject.toml").is_file()
    assert "template-setup" not in str(REPO_ROOT)


def test_modules_share_the_repo_inbox():
    # Read the source bindings, not the (test-isolated) module attributes.
    import bridge.bridge as b
    from kitchen.agents import maestro_budget_negotiation as m
    assert INBOX_DIR == REPO_ROOT / ".claude" / "inbox"
    assert "from kitchen.paths import" in Path(b.__file__).read_text()
    assert "from kitchen.paths import" in Path(m.__file__).read_text()


def test_dao_bridge_default_is_not_global_claude_dir(monkeypatch, tmp_path):
    from kitchen.dao_bridge.bridge import DAOBridge
    for var in ("DAO_ROOT", "DAO_INBOX_DIR", "DAO_STATE_FILE", "DAO_ALERTS_DIR"):  # use real defaults
        monkeypatch.delenv(var, raising=False)
    bridge = DAOBridge()
    assert Path(bridge.inbox_dir).resolve() == INBOX_DIR.resolve()
    assert str(Path.home() / ".claude" / "inbox") != str(Path(bridge.inbox_dir).resolve())


def test_relative_pizza_dir_resolves_under_pizzaforge():
    assert resolve_pizza_dir("pizzaslice/x") == PIZZAFORGE_DIR / "pizzaslice" / "x"
    assert resolve_pizza_dir("/abs/y") == Path("/abs/y")


def test_kitchen_state_has_no_absolute_paths():
    import json
    state = json.loads((PIZZAFORGE_DIR / "kitchen-state.json").read_text())
    for info in state.values():
        assert not Path(info["pizza_dir"]).is_absolute()


def test_boring_root_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv("BORING_ROOT", str(tmp_path))
    assert paths._find_repo_root() == tmp_path.resolve()
