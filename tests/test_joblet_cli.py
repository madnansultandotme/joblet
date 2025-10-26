"""Tests for the Joblet CLI interface."""

from pathlib import Path

import yaml
from click.testing import CliRunner
from rich.console import Console

import joblet


def _write_config(tmp_path: Path, data: dict) -> Path:
    config_path = tmp_path / "joblet.yml"
    config_path.write_text(yaml.dump(data), encoding="utf-8")
    return config_path


def _prepare_console() -> None:
    # Use a plain console to avoid ANSI colour codes in captured output during tests.
    joblet.console = Console(force_terminal=False, color_system=None)


def test_cli_lists_tasks(tmp_path):
    config_path = _write_config(
        tmp_path,
        {
            "lint": ["echo lint"],
            "test": ["echo test"],
        },
    )
    _prepare_console()

    runner = CliRunner()
    result = runner.invoke(joblet.cli, ["--file", str(config_path), "--list"])

    assert result.exit_code == 0
    assert "Available tasks" in result.output
    assert "- lint" in result.output
    assert "- test" in result.output


def test_cli_executes_task_in_dry_run(tmp_path):
    config_path = _write_config(
        tmp_path,
        {
            "build": "echo build",
        },
    )
    _prepare_console()

    runner = CliRunner()
    result = runner.invoke(
        joblet.cli,
        ["--file", str(config_path), "--dry-run", "build"],
    )

    assert result.exit_code == 0
    assert "Executing: echo build" in result.output
    assert "Task 'build' completed successfully." in result.output


def test_cli_parallel_flag_reports_not_implemented(tmp_path):
    config_path = _write_config(
        tmp_path,
        {
            "lint": "echo lint",
        },
    )
    _prepare_console()

    runner = CliRunner()
    result = runner.invoke(
        joblet.cli,
        ["--file", str(config_path), "--parallel", "lint"],
    )

    assert result.exit_code == 0
    assert "--parallel is not implemented" in result.output


def test_cli_explain_flag_reports_not_implemented(tmp_path):
    config_path = _write_config(
        tmp_path,
        {
            "lint": "echo lint",
        },
    )
    _prepare_console()

    runner = CliRunner()
    result = runner.invoke(
        joblet.cli,
        ["--file", str(config_path), "--explain", "lint"],
    )

    assert result.exit_code == 0
    assert "--explain is not implemented" in result.output
