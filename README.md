# Joblet: A Lightweight Python Task Runner

Joblet is a simple, cross-platform task runner built in Python. It allows developers to define and execute project tasks using a straightforward `joblet.yml` file, offering a more intuitive alternative to complex Makefiles or shell scripts.

## Features

- **Simple Task Definitions**: Define tasks in `joblet.yml` using single strings, `&&` separated commands, lists of commands, or even references to other tasks.
- **Environment-Specific Commands**: Support for defining different command blocks for various environments (e.g., `dev`, `prod`).
- **Recursive Task Execution**: Tasks can call other tasks, enabling modular and reusable workflows.
- **Circular Reference Prevention**: Built-in mechanism to detect and prevent infinite loops caused by circular task dependencies.
- **.env File Support**: Easily load environment variables from `.env` files.
- **Rich CLI**: A command-line interface built with Click, offering various options for controlling task execution.

## Installation

```bash
pip install joblet
```

## Usage

### Basic Execution

To run a task defined in your `joblet.yml`:

```bash
joblet <task_name>
```

### CLI Options

- `--dry-run`: Show commands without running them.
- `--file / -f <file_path>`: Use a custom `joblet.yml` config file.
- `--env`: Load environment variables from a `.env` file.
- `--env-mode <mode>`: Execute environment-specific command blocks (e.g., `dev`, `prod`).
- `--confirm`: Prompt for confirmation before executing each command.
- `--timeout <seconds>`: Set a maximum execution time for each command.
- `--verbose / -v`: Show full command output.
- `--silent`: Suppress all output except errors.
- `--only-errors`: Only show output for failed commands.
- `--init`: Generate a sample `joblet.yml` in the current directory.
- `--list`: List all available tasks defined in `joblet.yml`.
- `--explain <task_name>`: Explain the nested sub-task execution for a given task (Not yet implemented).

## `joblet.yml` Examples

```yaml
# A simple command
lint:
  - echo "Running lint..."
  - echo "Linting complete."

# A task with multiple commands separated by &&
format:
  "black . && isort ."

# A task referencing other tasks
full_ci:
  - lint
  - test
  - echo "CI pipeline complete."

# Environment-specific commands
build:
  dev:
    - echo "Building for development..."
  prod:
    - echo "Building for production..."
```

## Development

### Dependencies

Joblet relies on the following Python packages:

- `Click`: For building the command-line interface.
- `PyYAML`: For parsing `joblet.yml` configuration files.
- `rich`: For beautiful terminal output and styling.
- `python-dotenv`: For loading environment variables from `.env` files.

### Running Tests

Install development dependencies and run the test suite with `pytest`:

```bash
pip install -r requirements-dev.txt
pytest
```

### Packaging

Build a source distribution and wheel ready for upload to PyPI:

```bash
python -m build
```

The project defines its build backend in `pyproject.toml` and uses `setup.py` for packaging metadata.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is licensed under the MIT License.

