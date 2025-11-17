"""Fix applicators for workflow fixes."""

import yaml
from typing import Any


def apply_secret_fix(workflow: str) -> str:
    """Add missing secret reference to workflow."""
    try:
        workflow_dict = yaml.safe_load(workflow)
        if not workflow_dict:
            return workflow

        jobs = workflow_dict.get("jobs", {})
        for job_name, job_data in jobs.items():
            steps = job_data.get("steps", [])
            for step in steps:
                env = step.get("env", {})
                if "SONAR_TOKEN" not in env:
                    env["SONAR_TOKEN"] = "${{ secrets.SONAR_TOKEN }}"
                    step["env"] = env

        return yaml.dump(workflow_dict, default_flow_style=False)
    except Exception:
        return workflow


def apply_config_fix(
    workflow: str,
    project_key: str,
    org_key: str,
) -> str:
    """Fix configuration in workflow."""
    try:
        workflow_dict = yaml.safe_load(workflow)
        if not workflow_dict:
            return workflow

        jobs = workflow_dict.get("jobs", {})
        for job_name, job_data in jobs.items():
            steps = job_data.get("steps", [])
            for step in steps:
                if "sonar" in step.get("name", "").lower():
                    env = step.get("env", {})
                    env["SONAR_PROJECT_KEY"] = project_key
                    env["SONAR_ORGANIZATION"] = org_key
                    step["env"] = env

        return yaml.dump(workflow_dict, default_flow_style=False)
    except Exception:
        return workflow


def apply_scanner_fix(workflow: str, scanner_type: str) -> str:
    """Fix scanner installation in workflow."""
    try:
        workflow_dict = yaml.safe_load(workflow)
        if not workflow_dict:
            return workflow

        jobs = workflow_dict.get("jobs", {})
        for job_name, job_data in jobs.items():
            steps = job_data.get("steps", [])
            scanner_step = None
            for i, step in enumerate(steps):
                if "sonar" in step.get("name", "").lower() or "sonar" in step.get(
                    "uses", ""
                ).lower():
                    scanner_step = i
                    break

            if scanner_step is not None and scanner_type == "dotnet-sonarscanner":
                steps[scanner_step] = {
                    "name": "Install .NET SonarScanner",
                    "run": "dotnet tool install --global dotnet-sonarscanner",
                }

        return yaml.dump(workflow_dict, default_flow_style=False)
    except Exception:
        return workflow


def apply_path_fix(workflow: str, correct_paths: dict[str, str]) -> str:
    """Fix path issues in workflow."""
    try:
        workflow_dict = yaml.safe_load(workflow)
        if not workflow_dict:
            return workflow

        for old_path, new_path in correct_paths.items():
            workflow = workflow.replace(old_path, new_path)

        return workflow
    except Exception:
        return workflow

