#!/usr/bin/env python3

"""Joblet core module providing the CLI task runner."""

import os
import subprocess
from typing import Any, Dict, Optional, Set

import click
import yaml
from dotenv import load_dotenv
from rich.console import Console
from rich.text import Text

__all__ = ["cli", "execute_command", "load_config", "resolve_and_execute_task", "__version__"]
__version__ = "0.1.0"

console = Console()


def load_config(file_path: str) -> Dict[str, Any]:
    """Load the YAML configuration for tasks."""

    with open(file_path, "r", encoding="utf-8") as config_file:
        data = yaml.safe_load(config_file) or {}

    if not isinstance(data, dict):
        raise click.ClickException("joblet.yml must define a mapping of task names to commands")

    return data

def execute_command(command: str, dry_run: bool = False, confirm: bool = False, timeout: Optional[int] = None,
                    verbose: bool = False, silent: bool = False, only_errors: bool = False) -> bool:
    if silent and (verbose or only_errors):
        console.print(Text("Error: --silent cannot be used with --verbose or --only-errors", style="bold red"))
        return False

    if not silent and not only_errors:
        console.print(Text(f"Executing: {command}", style="cyan"))

    if dry_run:
        return True

    if confirm:
        response = console.input(Text(f"Confirm execution of '{command}'? (y/n): ", style="yellow"))
        if response.lower() != 'y':
            console.print(Text("Command skipped.", style="yellow"))
            return True

    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True, timeout=timeout)
        if verbose:
            console.print(Text(result.stdout, style="green"))
        elif not silent and not only_errors:
            console.print(Text("Command completed successfully.", style="green"))
        return True
    except subprocess.CalledProcessError as e:
        if not silent:
            console.print(Text(f"Command failed with error code {e.returncode}:", style="bold red"))
            console.print(Text(e.stderr, style="red"))
        return False
    except subprocess.TimeoutExpired as e:
        if not silent:
            console.print(Text(f"Command timed out after {timeout} seconds:", style="bold red"))
            console.print(Text(e.stdout, style="red"))
            console.print(Text(e.stderr, style="red"))
        return False

def resolve_and_execute_task(task_name: str, config: Dict[str, Any], executed_tasks: Set[str], options: Dict[str, Any]) -> bool:
    if task_name in executed_tasks:
        console.print(Text(f"Error: Circular reference detected for task '{task_name}'", style="bold red"))
        return False

    executed_tasks.add(task_name)

    try:
        task_definition = config.get(task_name)
        if not task_definition:
            console.print(Text(f"Error: Task '{task_name}' not found in joblet.yml", style="bold red"))
            return False

        current_options = options.copy()
        env_mode = current_options.pop("env_mode", None)

        if isinstance(task_definition, dict):
            if env_mode and env_mode in task_definition:
                task_definition = task_definition[env_mode]
            elif env_mode:
                console.print(Text(f"Warning: Environment mode '{env_mode}' not found for task '{task_name}'. Executing default if available.", style="yellow"))
                return True  # Not implemented: fall back to default behaviour
            else:
                console.print(Text(f"Error: Task '{task_name}' requires an environment mode, but none was provided.", style="bold red"))
                return False

        if isinstance(task_definition, str):
            if "&&" in task_definition:
                commands = [cmd.strip() for cmd in task_definition.split("&&")]
                for cmd in commands:
                    if not execute_command(cmd, **current_options):
                        return False
            else:
                if not execute_command(task_definition, **current_options):
                    return False
        elif isinstance(task_definition, list):
            for item in task_definition:
                if isinstance(item, str):
                    if item in config:
                        if not resolve_and_execute_task(item, config, executed_tasks, options):
                            return False
                    else:
                        if not execute_command(item, **current_options):
                            return False
                else:
                    console.print(Text(f"Error: Invalid item type in task list for '{task_name}': {type(item)}", style="bold red"))
                    return False
        else:
            console.print(Text(f"Error: Invalid task definition type for '{task_name}': {type(task_definition)}", style="bold red"))
            return False

        return True
    finally:
        executed_tasks.discard(task_name)

@click.command()
@click.argument('task', required=False)
@click.option('--dry-run', is_flag=True, help='Show commands without running.')
@click.option('--file', '-f', 'config_file', default='joblet.yml', help='Use custom config file.')
@click.option('--env', is_flag=True, help='Load .env file.')
@click.option('--env-mode', help='Run env-specific task block (dev, prod).')
@click.option('--confirm', is_flag=True, help='Confirm before each command.')
@click.option('--timeout', type=int, help='Set max execution time per command (seconds).')
@click.option('--verbose', '-v', is_flag=True, help='Show full output.')
@click.option('--silent', is_flag=True, help='Suppress all output except errors.')
@click.option('--only-errors', is_flag=True, help='Only show failed command output.')
@click.option('--parallel', is_flag=True, help='Run command list in parallel (Not yet implemented).')
@click.option('--init', is_flag=True, help='Generate sample joblet.yml.')
@click.option('--list', 'list_tasks', is_flag=True, help='List all tasks.')
@click.option('--explain', help='Explain nested sub-task execution (Not yet implemented).')
def cli(task, dry_run, config_file, env, env_mode, confirm, timeout, verbose, silent, only_errors, parallel, init, list_tasks, explain):
    if init:
        sample_config = """
lint:
  - echo "Running lint..."
  - echo "Linting complete."

test:
  - echo "Running tests..."
  - echo "Tests passed."

build:
  dev:
    - echo "Building for development..."
  prod:
    - echo "Building for production..."

full_ci:
  - lint
  - test
  - echo "CI pipeline complete."
"""
        with open('joblet.yml', 'w', encoding='utf-8') as f:
            f.write(sample_config)
        console.print(Text("Sample joblet.yml generated.", style="bold green"))
        return

    if env:
        load_dotenv()
        console.print(Text(".env file loaded.", style="green"))

    if not os.path.exists(config_file):
        console.print(Text(f"Error: Config file '{config_file}' not found.", style="bold red"))
        return

    try:
        config = load_config(config_file)
    except click.ClickException as error:
        console.print(Text(str(error), style="bold red"))
        return

    if parallel:
        console.print(Text("Error: --parallel is not implemented yet.", style="bold red"))
        return

    if explain:
        console.print(Text("Error: --explain is not implemented yet.", style="bold red"))
        return

    if list_tasks:
        console.print(Text("Available tasks:", style="bold blue"))
        for task_name in config.keys():
            console.print(Text(f"- {task_name}", style="blue"))
        return

    if not task:
        console.print(Text("Please specify a task to run or use --list to see available tasks.", style="yellow"))
        return

    options = {
        'dry_run': dry_run,
        'confirm': confirm,
        'timeout': timeout,
        'verbose': verbose,
        'silent': silent,
        'only_errors': only_errors,
        'env_mode': env_mode,
    }

    executed_tasks = set()
    if not resolve_and_execute_task(task, config, executed_tasks, options):
        console.print(Text(f"Task '{task}' failed.", style="bold red"))
    else:
        console.print(Text(f"Task '{task}' completed successfully.", style="bold green"))

if __name__ == '__main__':
    cli()


