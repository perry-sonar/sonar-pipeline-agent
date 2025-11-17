# SonarQube Best Practices

## Project Key Format

- Project keys must be unique within an organization
- Format: `{org_key}_{repo_name}` for single-module projects
- Use alphanumeric characters, underscores, and hyphens only
- Avoid special characters

## Quality Gates

- Enable quality gate check in CI/CD to fail builds on quality gate failures
- Configure thresholds in SonarQube UI
- Quality gates check code quality metrics

## Coverage Reporting

- Coverage reporting requires test execution and coverage tool integration
- Configure coverage file paths in sonar-project.properties or workflow files
- Common coverage formats: LCOV, Cobertura, JaCoCo

## CI/CD Integration

- Run tests before SonarQube scan
- Use appropriate scanner for your language/build system
- Configure caching for dependencies
- Set up secrets securely (SONAR_TOKEN)

