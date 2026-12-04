---
title: How to Install
description: Learn how to install IndexNow for Python using pip, uv, or Homebrew. Quick installation guide and step-by-step instructions.
tags:
    - Installation
    - PyPI
    - uv
    - Homebrew
---

# How to Install
## Prerequisites
* [Python 3.11 or higher](https://www.python.org)
* Linux, macOS, or Windows operating system

Assuming that Python is installed already, you can install IndexNow for Python with any of the following package managers: pip, uv, or Homebrew.

## PyPI
For [PyPI](https://pypi.org/project/index-now-for-python/), execute this command in the terminal:

```shell title=""
pip install index-now-for-python
```

Keep the package up to date with this command:

```shell title=""
pip install --upgrade index-now-for-python
```

## uv
If you use the [uv](https://docs.astral.sh/uv/) package and project manager, execute this command in the terminal to add IndexNow for Python as a dependency to your project. This requires a uv project. If you don't have one yet, create it with `uv init` first:

```shell title=""
uv add index-now-for-python
```

Then run your scripts in the project environment:

```shell title=""
uv run python script.py
```

Keep the package up to date with this command:

```shell title=""
uv sync --upgrade-package index-now-for-python
```

Alternatively, install IndexNow for Python directly into the current virtual environment without updating the project's dependencies:

```shell title=""
uv pip install index-now-for-python
```

## Homebrew
If you already have installed the [Homebrew](https://brew.sh) package manager for Mac and Linux, execute this terminal command to tap and install IndexNow for Python:

```shell title=""
brew tap jakob-bagterp/index-now-for-python
brew install index-now-for-python
```

Homebrew installs IndexNow for Python for its own Python 3.11, so run your scripts with Homebrew's `python3.11`:

```shell title=""
"$(brew --prefix python@3.11)/bin/python3.11" script.py
```

Use the same commands to keep the package up to date with Homebrew.
