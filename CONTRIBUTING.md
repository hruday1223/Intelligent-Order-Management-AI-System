# Contributing to Intelligent Order Management AI System

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/Intelligent-Order-Management-AI-System.git`
3. Create a virtual environment: `python -m venv venv`
4. Install dependencies: `pip install -r requirements.txt`
5. Install dev dependencies: `pip install pytest pytest-cov black flake8`
6. Create a branch: `git checkout -b feature/your-feature-name`

## Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to all functions and classes
- Run `black` for formatting: `black .`
- Run `flake8` for linting: `flake8 .`

## Testing

- Write tests for new features
- Ensure all tests pass: `pytest tests/ -v`
- Maintain test coverage above 80%: `pytest tests/ --cov=agents --cov=utils`

## Pull Request Process

1. Update the README.md with details of changes if applicable
2. Update the requirements.txt if you add dependencies
3. Ensure all tests pass and code is formatted
4. Submit a pull request with a clear description of changes
5. Link any relevant issues

## Adding New Agents

To add a new agent to the pipeline:

1. Create a new file in `agents/` directory
2. Implement the agent class with required methods
3. Add agent initialization to `order_system.py`
4. Write tests in `tests/`
5. Update documentation

## Reporting Bugs

Open an issue with:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Environment details (Python version, OS, etc.)

## Feature Requests

Open an issue with:
- Clear description of the feature
- Use case / motivation
- Proposed implementation (optional)

## Questions?

Contact: hruday1223@gmail.com
