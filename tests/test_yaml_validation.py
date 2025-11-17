"""Tests for YAML validation."""

import pytest

from src.tools.yaml_validation import validate_workflow_yaml


def test_valid_workflow_yaml() -> None:
    """Test valid workflow YAML."""
    yaml_content = """name: SonarQube Analysis

on:
  push:
    branches: [main]
  pull_request:
    types: [opened]

jobs:
  sonarqube:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4
      - name: Run
        run: echo "test"
"""
    is_valid, error = validate_workflow_yaml(yaml_content)
    assert is_valid
    assert error == "Valid workflow YAML"


def test_invalid_yaml_syntax() -> None:
    """Test invalid YAML syntax."""
    yaml_content = """name: SonarQube Analysis
on:
  push:
    branches: [main
"""
    is_valid, error = validate_workflow_yaml(yaml_content)
    assert not is_valid
    assert "Invalid YAML syntax" in error


def test_missing_name() -> None:
    """Test workflow missing name."""
    yaml_content = """on:
  push:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    steps: []
"""
    is_valid, error = validate_workflow_yaml(yaml_content)
    assert not is_valid
    assert "name" in error


def test_missing_jobs() -> None:
    """Test workflow missing jobs."""
    yaml_content = """name: Test
on:
  push:
    branches: [main]
"""
    is_valid, error = validate_workflow_yaml(yaml_content)
    assert not is_valid
    assert "jobs" in error


def test_missing_runs_on() -> None:
    """Test job missing runs-on."""
    yaml_content = """name: Test
on:
  push:
    branches: [main]
jobs:
  test:
    steps: []
"""
    is_valid, error = validate_workflow_yaml(yaml_content)
    assert not is_valid
    assert "runs-on" in error

