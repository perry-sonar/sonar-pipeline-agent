"""Build system detection utilities."""

from pathlib import Path


def detect_build_systems(repo_path: Path, languages: list[str]) -> list[str]:
    """Detect build systems in repository."""
    build_systems: set[str] = set()

    if "java" in languages:
        if (repo_path / "pom.xml").exists():
            build_systems.add("maven")
        if any(repo_path.rglob("build.gradle")) or any(repo_path.rglob("build.gradle.kts")):
            build_systems.add("gradle")

    if "javascript" in languages or "typescript" in languages:
        if (repo_path / "package.json").exists():
            if (repo_path / "yarn.lock").exists():
                build_systems.add("yarn")
            else:
                build_systems.add("npm")

    if "csharp" in languages:
        if any(repo_path.rglob("*.sln")):
            build_systems.add("dotnet-solution")
        elif any(repo_path.rglob("*.csproj")) or any(repo_path.rglob("*.fsproj")):
            build_systems.add("dotnet")

    if "python" in languages:
        if (repo_path / "pyproject.toml").exists():
            build_systems.add("poetry")
        elif (repo_path / "setup.py").exists():
            build_systems.add("setuptools")
        elif (repo_path / "Pipfile").exists():
            build_systems.add("pipenv")

    if "go" in languages:
        if (repo_path / "go.mod").exists():
            build_systems.add("go-modules")

    if "rust" in languages:
        if (repo_path / "Cargo.toml").exists():
            build_systems.add("cargo")

    return sorted(build_systems)

