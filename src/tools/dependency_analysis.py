"""Dependency analysis utilities."""

from pathlib import Path


def extract_dependencies(repo_path: Path, build_systems: list[str]) -> dict[str, str]:
    """Extract key dependencies and versions."""
    dependencies: dict[str, str] = {}

    if "maven" in build_systems:
        pom_file = repo_path / "pom.xml"
        if pom_file.exists():
            try:
                import xml.etree.ElementTree as ET

                tree = ET.parse(pom_file)
                root = tree.getroot()
                ns = {"maven": "http://maven.apache.org/POM/4.0.0"}
                parent = root.find("maven:parent", ns)
                if parent is not None:
                    version = parent.find("maven:version", ns)
                    if version is not None:
                        dependencies["maven-parent-version"] = version.text or ""
            except Exception:
                pass

    if "npm" in build_systems or "yarn" in build_systems:
        package_json = repo_path / "package.json"
        if package_json.exists():
            try:
                import json

                content = json.loads(package_json.read_text())
                deps = content.get("dependencies", {})
                for key in ["react", "vue", "angular", "typescript", "node"]:
                    if key in deps:
                        dependencies[key] = deps[key]
            except Exception:
                pass

    if "python" in str(build_systems):
        pyproject = repo_path / "pyproject.toml"
        if pyproject.exists():
            try:
                try:
                    import tomllib

                    content = tomllib.loads(pyproject.read_text())
                except ImportError:
                    import tomli

                    content = tomli.loads(pyproject.read_text())
                deps = content.get("project", {}).get("dependencies", [])
                for dep in deps[:5]:
                    if isinstance(dep, str) and (">=" in dep or "==" in dep):
                        parts = dep.split(">=") if ">=" in dep else dep.split("==")
                        dependencies[parts[0].strip()] = parts[1].strip() if len(parts) > 1 else ""
            except Exception:
                pass

    return dependencies

