# SonarQube Scanner Selection Guide

## Scanner Types

### dotnet-sonarscanner
- **Use for**: .NET/C# projects ONLY
- **Installation**: `dotnet tool install --global dotnet-sonarscanner`
- **Requirements**: .NET SDK
- **Pattern**: Begin/End/Execute pattern
- **Documentation**: https://docs.sonarqube.org/latest/analysis/scan/sonarscanner-for-dotnet/

### maven-sonarscanner
- **Use for**: Java Maven projects
- **Configuration**: Configure in pom.xml with sonar-maven-plugin
- **Execution**: Run `mvn sonar:sonar` after build
- **Documentation**: https://docs.sonarqube.org/latest/analysis/scan/sonarscanner-for-maven/

### sonarqube-scan-action
- **Use for**: JavaScript/TypeScript/Node.js projects on GitHub Actions
- **Action**: `SonarSource/sonarqube-scan-action@v6`
- **Benefits**: Automatic setup and execution
- **Documentation**: https://github.com/SonarSource/sonarqube-scan-action

### sonar-scanner-cli
- **Use for**: Other languages (Python, Go, Rust, etc.)
- **Installation**: Download from SonarQube website
- **Configuration**: Requires sonar-project.properties
- **Documentation**: https://docs.sonarqube.org/latest/analysis/scan/sonarscanner/

## Selection Rules

1. **Never assume scanner type based on repository name alone**
2. **Always check detected languages and build systems**
3. **Validate scanner choice against repository context**

