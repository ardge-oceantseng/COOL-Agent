from click.testing import CliRunner
from ntu_cool.cli import cli


def test_version_flag_prints_version():
    result = CliRunner().invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_help_lists_subcommands():
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0
    for cmd in ("setup", "starred", "todo", "course", "prep", "reset", "whoami"):
        assert cmd in result.output
