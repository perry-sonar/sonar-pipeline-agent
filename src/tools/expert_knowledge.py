"""Expert knowledge tools for SonarQube guidance."""


def search_documentation(query: str) -> list[dict[str, str]]:
    """Simple in-memory RAG for SonarQube documentation."""
    knowledge_base = {
        "dotnet-sonarscanner": {
            "content": "Use dotnet-sonarscanner for .NET/C# projects. Install via 'dotnet tool install --global dotnet-sonarscanner'. Requires .NET SDK. Use Begin/End/Execute pattern.",
            "source": "SonarQube .NET Scanner Documentation",
        },
        "maven-sonarscanner": {
            "content": "Use maven-sonarscanner for Java Maven projects. Configure in pom.xml with sonar-maven-plugin. Run 'mvn sonar:sonar' after build.",
            "source": "SonarQube Maven Scanner Documentation",
        },
        "sonarqube-scan-action": {
            "content": "Use SonarSource/sonarqube-scan-action@v6 for JavaScript/TypeScript/Node.js projects on GitHub Actions. Provides automatic setup and execution.",
            "source": "SonarQube GitHub Action Documentation",
        },
        "sonar-scanner-cli": {
            "content": "Use sonar-scanner CLI for other languages (Python, Go, Rust, etc.). Download from SonarQube website. Requires sonar-project.properties configuration.",
            "source": "SonarQube Scanner CLI Documentation",
        },
        "project-key": {
            "content": "Project keys must be unique within an organization. Format: {org_key}_{repo_name} for single-module projects. Use alphanumeric characters, underscores, and hyphens.",
            "source": "SonarQube Project Key Guidelines",
        },
        "quality-gate": {
            "content": "Quality gates check code quality metrics. Enable quality gate check in CI/CD to fail builds on quality gate failures. Configure thresholds in SonarQube UI.",
            "source": "SonarQube Quality Gate Documentation",
        },
        "coverage": {
            "content": "Coverage reporting requires test execution and coverage tool integration. Configure coverage file paths in sonar-project.properties or workflow files.",
            "source": "SonarQube Coverage Documentation",
        },
    }

    results = []
    query_lower = query.lower()

    for key, doc in knowledge_base.items():
        if key in query_lower or any(word in doc["content"].lower() for word in query_lower.split()):
            results.append(doc)

    return results


def get_best_practices(language: str, build_system: str) -> list[str]:
    """Get best practices for language and build system combination."""
    practices: dict[str, list[str]] = {
        "java-maven": [
            "Run 'mvn clean verify' before sonar:sonar",
            "Configure sonar-maven-plugin in pom.xml",
            "Set sonar.java.binaries property for multi-module projects",
        ],
        "csharp-dotnet": [
            "Use dotnet build before sonarscanner begin",
            "Configure sonar-project.properties for advanced settings",
            "Ensure .NET SDK version compatibility",
        ],
        "javascript-npm": [
            "Run 'npm install' before SonarQube scan",
            "Use SonarSource/sonarqube-scan-action@v6 for GitHub Actions",
            "Configure sonar.javascript.lcov.reportPaths for coverage",
        ],
        "python-pip": [
            "Install dependencies before scanning",
            "Configure sonar.python.coverage.reportPaths",
            "Use virtual environment for dependency isolation",
        ],
    }

    key = f"{language.lower()}-{build_system.lower()}"
    return practices.get(key, ["Follow SonarQube documentation for your language"])


def troubleshoot_error(error_message: str) -> str:
    """Provide troubleshooting guidance for common errors."""
    error_lower = error_message.lower()

    if "authentication" in error_lower or "unauthorized" in error_lower:
        return "Check SONAR_TOKEN secret is set correctly. Verify token has required permissions."

    if "project key" in error_lower or "already exists" in error_lower:
        return "Project key must be unique. Check if project already exists in SonarQube organization."

    if "not found" in error_lower or "404" in error_lower:
        return "Verify SonarQube URL and project key are correct. Check organization access."

    if "timeout" in error_lower:
        return "Increase timeout settings. Check network connectivity to SonarQube server."

    return "Review SonarQube logs and documentation. Check configuration parameters."

