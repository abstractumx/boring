from kitchen.main import app
from typer.testing import CliRunner


def test_chef_help():
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "bake" in result.output


def test_chef_status_reads_registry():
    result = CliRunner().invoke(app, ["status"])
    assert result.exit_code == 0, result.output
    assert "test-project-1" in result.output
