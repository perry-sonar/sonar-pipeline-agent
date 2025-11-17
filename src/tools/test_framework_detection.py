"""Test framework detection utilities."""

from pathlib import Path


def detect_test_frameworks(repo_path: Path, languages: list[str]) -> list[str]:
    """Detect test frameworks in repository."""
    frameworks: set[str] = set()

    if "java" in languages:
        if any(repo_path.rglob("*Test.java")) or any(repo_path.rglob("*Tests.java")):
            frameworks.add("junit")
        if any(repo_path.rglob("testng.xml")):
            frameworks.add("testng")

    if "python" in languages:
        if any(repo_path.rglob("test_*.py")) or any(repo_path.rglob("*_test.py")):
            if (repo_path / "pytest.ini").exists() or (repo_path / "pyproject.toml").exists():
                frameworks.add("pytest")
            else:
                frameworks.add("unittest")

    if "javascript" in languages or "typescript" in languages:
        package_json = repo_path / "package.json"
        if package_json.exists():
            try:
                import json

                content = json.loads(package_json.read_text())
                deps = {**content.get("dependencies", {}), **content.get("devDependencies", {})}
                if "jest" in deps:
                    frameworks.add("jest")
                elif "mocha" in deps:
                    frameworks.add("mocha")
                elif "jasmine" in deps:
                    frameworks.add("jasmine")
            except Exception:
                pass

    if "csharp" in languages:
        if any(repo_path.rglob("*Test.cs")) or any(repo_path.rglob("*Tests.cs")):
            frameworks.add("xunit")
            if any(repo_path.rglob("*.nunit")):
                frameworks.add("nunit")

    if "go" in languages:
        if any(repo_path.rglob("*_test.go")):
            frameworks.add("go-testing")

    if "rust" in languages:
        if any(repo_path.rglob("*test.rs")) or any(repo_path.rglob("*tests.rs")):
            frameworks.add("cargo-test")

    return sorted(frameworks)

