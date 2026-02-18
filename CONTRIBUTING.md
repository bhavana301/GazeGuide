# Contributing to GazeControl

Thank you for your interest in contributing! Bug reports, feature ideas, code improvements, and documentation updates are all welcome.

## Reporting Bugs

When reporting a bug, please include:

- A clear, descriptive title
- Steps to reproduce
- Your OS and Python version
- Any relevant output or screenshots

## Suggesting Features

Open an issue with the **Enhancement** label. Describe the feature and why it would help.

## Code Contributions

1. Fork and clone the repository
2. Create a branch: `git checkout -b feature/your-feature`
3. Set up the environment:
   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
4. Make your changes, test thoroughly, and submit a pull request

## Style

- Use type hints where appropriate
- Add docstrings for functions and classes
- Keep dependencies minimal
