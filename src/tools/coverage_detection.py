"""Code coverage tool detection utilities."""

from pathlib import Path


def detect_coverage_tools(repo_path: Path, languages: list[str]) -> list[str]:
    """Detect code coverage tools in repository."""
    tools: set[str] = set()

    if "java" in languages:
        if any(repo_path.rglob("jacoco.xml")) or any(repo_path.rglob("jacoco.exec")):
            tools.add("jacoco")

    if "python" in languages:
        if (repo_path / ".coveragerc").exists() or (repo_path / "setup.cfg").exists():
            tools.add("coverage.py")
        pyproject = repo_path / "pyproject.toml"
        if pyproject.exists():
            try:
                try:
                    import tomllib

                    content = tomllib.loads(pyproject.read_text())
                except ImportError:
                    import tomli

                    content = tomli.loads(pyproject.read_text())
                if "coverage" in str(content):
                    tools.add("coverage.py")
            except Exception:
                pass

    if "javascript" in languages or "typescript" in languages:
        package_json = repo_path / "package.json"
        if package_json.exists():
            try:
                import json

                content = json.loads(package_json.read_text())
                deps = {**content.get("dependencies", {}), **content.get("devDependencies", {})}
                if "nyc" in deps or "istanbul" in deps:
                    tools.add("istanbul")
                elif "jest" in deps:
                    tools.add("jest-coverage")
            except Exception:
                pass

    if "csharp" in languages:
        if any(repo_path.rglob("coverlet*.dll")) or any(repo_path.rglob("*.coverage")):
            tools.add("coverlet")

    if "go" in languages:
        if any(repo_path.rglob("*.out")) or any(repo_path.rglob("coverage.out")):
            tools.add("gocov")

    return sorted(tools)

