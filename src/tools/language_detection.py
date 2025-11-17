"""Language detection utilities."""

from pathlib import Path


def detect_languages(repo_path: Path) -> list[str]:
    """Detect programming languages in repository."""
    languages: set[str] = set()
    language_files: dict[str, list[str]] = {
        "python": ["*.py", "pyproject.toml", "setup.py", "requirements.txt", "Pipfile"],
        "javascript": ["*.js", "*.jsx", "package.json", "yarn.lock", "package-lock.json"],
        "typescript": ["*.ts", "*.tsx", "tsconfig.json"],
        "java": ["*.java", "pom.xml", "build.gradle", "build.gradle.kts"],
        "csharp": ["*.cs", "*.csproj", "*.sln", "*.fsproj"],
        "go": ["*.go", "go.mod", "go.sum"],
        "rust": ["*.rs", "Cargo.toml", "Cargo.lock"],
        "ruby": ["*.rb", "Gemfile", "Rakefile"],
        "php": ["*.php", "composer.json"],
        "kotlin": ["*.kt", "*.kts"],
        "swift": ["*.swift", "Package.swift"],
        "scala": ["*.scala", "build.sbt"],
        "cpp": ["*.cpp", "*.cxx", "*.cc", "*.hpp", "*.hxx", "*.hh", "CMakeLists.txt"],
        "c": ["*.c", "*.h", "CMakeLists.txt"],
    }

    for language, patterns in language_files.items():
        for pattern in patterns:
            matches = list(repo_path.rglob(pattern))
            if matches:
                languages.add(language)

    return sorted(languages)

