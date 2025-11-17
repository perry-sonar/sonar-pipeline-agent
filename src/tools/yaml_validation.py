"""YAML validation for workflow files."""

import yaml
from typing import Any


def validate_workflow_yaml(yaml_content: str) -> tuple[bool, str]:
    """Validate YAML syntax and GitHub Actions workflow structure."""
    try:
        data = yaml.safe_load(yaml_content)
    except yaml.YAMLError as e:
        return False, f"Invalid YAML syntax: {e}"

    if data is None:
        return False, "Workflow must be a YAML object"

    if not isinstance(data, dict):
        return False, "Workflow must be a YAML object"

    if "name" not in data:
        return False, "Workflow must have a 'name' field"

    has_on = "on" in data or True in data
    if not has_on:
        return False, "Workflow must have an 'on' field"

    if "jobs" not in data:
        return False, "Workflow must have a 'jobs' field"

    if not isinstance(data["jobs"], dict):
        return False, "Workflow 'jobs' must be an object"

    for job_name, job_data in data["jobs"].items():
        if not isinstance(job_data, dict):
            return False, f"Job '{job_name}' must be an object"

        if "runs-on" not in job_data:
            return False, f"Job '{job_name}' must have a 'runs-on' field"

        if "steps" not in job_data:
            return False, f"Job '{job_name}' must have a 'steps' field"

        if not isinstance(job_data["steps"], list):
            return False, f"Job '{job_name}' steps must be a list"

        for step in job_data["steps"]:
            if not isinstance(step, dict):
                return False, f"Step in job '{job_name}' must be an object"

            if "name" not in step and "uses" not in step and "run" not in step:
                return False, f"Step in job '{job_name}' must have 'name', 'uses', or 'run'"

    return True, "Valid workflow YAML"


def validate_workflow_requirements(yaml_content: str) -> tuple[bool, list[str]]:
    """Validate workflow meets requirements."""
    errors: list[str] = []

    try:
        data = yaml.safe_load(yaml_content)
    except yaml.YAMLError:
        return False, ["Invalid YAML"]

    jobs = data.get("jobs", {})
    for job_name, job_data in jobs.items():
        runs_on = job_data.get("runs-on", "")
        if runs_on != "ubuntu-latest":
            errors.append(f"Job '{job_name}' must use 'ubuntu-latest' runner")

        steps = job_data.get("steps", [])
        for step in steps:
            if "run" in step:
                run_content = step["run"]
                if isinstance(run_content, str) and "\\" in run_content:
                    if not run_content.endswith("\\"):
                        errors.append(f"Step '{step.get('name', 'unnamed')}' has invalid line continuation")

    return len(errors) == 0, errors

