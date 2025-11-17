"""Scanner validation utilities."""

from ..models.repository import RepositoryContext


def validate_scanner_choice(scanner: str, context: RepositoryContext) -> tuple[bool, str]:
    """Validate scanner choice against detected languages and build systems."""
    languages = [lang.lower() for lang in context.languages]
    build_systems = [bs.lower() for bs in context.build_systems]

    if scanner == "dotnet-sonarscanner":
        if "csharp" not in languages and "c#" not in languages:
            return False, "dotnet-sonarscanner requires C#/.NET projects"
        return True, "Valid scanner for .NET project"

    if scanner == "maven-sonarscanner":
        if "maven" not in build_systems:
            return False, "maven-sonarscanner requires Maven build system"
        return True, "Valid scanner for Maven project"

    if scanner == "sonarqube-scan-action":
        js_languages = ["javascript", "typescript", "js", "ts"]
        if not any(lang in languages for lang in js_languages):
            return False, "sonarqube-scan-action is optimized for JavaScript/TypeScript projects"
        return True, "Valid scanner for JavaScript/TypeScript project"

    if scanner == "sonar-scanner-cli":
        return True, "sonar-scanner-cli supports all languages"

    return False, f"Unknown scanner type: {scanner}"

