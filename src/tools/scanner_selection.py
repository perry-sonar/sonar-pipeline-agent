"""Scanner selection logic based on repository context."""

from ..models.repository import RepositoryContext


def select_scanner(context: RepositoryContext) -> str:
    """Select appropriate SonarQube scanner based on repository context."""
    languages = [lang.lower() for lang in context.languages]
    build_systems = [bs.lower() for bs in context.build_systems]

    if "csharp" in languages or "c#" in languages:
        return "dotnet-sonarscanner"

    if "maven" in build_systems:
        return "maven-sonarscanner"

    js_languages = ["javascript", "typescript", "js", "ts"]
    if any(lang in languages for lang in js_languages):
        return "sonarqube-scan-action"

    return "sonar-scanner-cli"

