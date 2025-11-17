"""Workflow templates for different scanner types."""

from ..models.repository import RepositoryContext
from ..models.strategy import SonarQubeStrategy


def generate_dotnet_workflow(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
) -> str:
    """Generate .NET SonarQube workflow."""
    coverage_enabled = bool(context.coverage_tools) and strategy.workflow_structure.coverage_reporting
    quality_gate = strategy.workflow_structure.quality_gate

    workflow = f"""name: SonarQube Analysis

on:
  push:
    branches:
      - main
      - master
      - develop
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  sonarqube:
    name: SonarQube Analysis
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Setup .NET
        uses: actions/setup-dotnet@v4
        with:
          dotnet-version: '{context.dependencies.get("dotnet", "8.0.x")}'

      - name: Cache NuGet packages
        uses: actions/cache@v4
        with:
          path: ~/.nuget/packages
          key: ${{{{ runner.os }}}}-nuget-${{{{ hashFiles('**/*.csproj') }}}}
          restore-keys: |
            ${{{{ runner.os }}}}-nuget-

      - name: Install SonarQube Scanner for .NET
        uses: sonarsource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}

      - name: Build and analyze
        run: |
          dotnet sonarscanner begin /k:"{strategy.project_key}" /o:"{strategy.organization_key}" /d:sonar.token="${{{{ secrets.SONAR_TOKEN }}}}"
          dotnet build
          dotnet sonarscanner end /d:sonar.token="${{{{ secrets.SONAR_TOKEN }}}}"
"""

    if coverage_enabled:
        workflow += """
      - name: Upload coverage reports
        uses: codecov/codecov-action@v4
        with:
          files: ./coverage.xml
          flags: unittests
          name: codecov-umbrella
"""

    if quality_gate:
        workflow += """
      - name: SonarQube Quality Gate check
        uses: sonarsource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}
        with:
          args: >
            -Dsonar.qualitygate.wait=true
"""

    return workflow


def generate_maven_workflow(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
) -> str:
    """Generate Maven SonarQube workflow."""
    coverage_enabled = bool(context.coverage_tools) and strategy.workflow_structure.coverage_reporting
    quality_gate = strategy.workflow_structure.quality_gate
    java_version = context.dependencies.get("java", "17")

    workflow = f"""name: SonarQube Analysis

on:
  push:
    branches:
      - main
      - master
      - develop
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  sonarqube:
    name: SonarQube Analysis
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up JDK {java_version}
        uses: actions/setup-java@v4
        with:
          java-version: '{java_version}'
          distribution: 'temurin'
          cache: maven

      - name: Cache Maven dependencies
        uses: actions/cache@v4
        with:
          path: ~/.m2
          key: ${{{{ runner.os }}}}-m2-${{{{ hashFiles('**/pom.xml') }}}}
          restore-keys: |
            ${{{{ runner.os }}}}-m2-

      - name: Build and analyze
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}
        run: |
          mvn clean verify sonar:sonar \\
            -Dsonar.projectKey={strategy.project_key} \\
            -Dsonar.organization={strategy.organization_key} \\
            -Dsonar.host.url=https://sonarcloud.io \\
            -Dsonar.login=${{{{ secrets.SONAR_TOKEN }}}}
"""

    if coverage_enabled:
        workflow += """
      - name: Upload coverage reports
        uses: codecov/codecov-action@v4
        with:
          files: ./target/site/jacoco/jacoco.xml
          flags: unittests
          name: codecov-umbrella
"""

    if quality_gate:
        workflow += """
      - name: SonarQube Quality Gate check
        uses: sonarsource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}
        with:
          args: >
            -Dsonar.qualitygate.wait=true
"""

    return workflow


def generate_nodejs_workflow(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
) -> str:
    """Generate Node.js/TypeScript SonarQube workflow."""
    coverage_enabled = bool(context.coverage_tools) and strategy.workflow_structure.coverage_reporting
    quality_gate = strategy.workflow_structure.quality_gate
    node_version = context.dependencies.get("node", "20.x")

    workflow = f"""name: SonarQube Analysis

on:
  push:
    branches:
      - main
      - master
      - develop
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  sonarqube:
    name: SonarQube Analysis
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '{node_version}'
          cache: 'npm'

      - name: Install dependencies
        run: npm ci

      - name: Run tests
        run: npm test

      - name: SonarQube Scan
        uses: sonarsource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}
        with:
          args: >
            -Dsonar.projectKey={strategy.project_key}
            -Dsonar.organization={strategy.organization_key}
"""

    if coverage_enabled:
        workflow += """
      - name: Upload coverage reports
        uses: codecov/codecov-action@v4
        with:
          files: ./coverage/lcov.info
          flags: unittests
          name: codecov-umbrella
"""

    if quality_gate:
        workflow += """
      - name: SonarQube Quality Gate check
        uses: sonarsource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}
        with:
          args: >
            -Dsonar.qualitygate.wait=true
"""

    return workflow


def generate_cli_workflow(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
) -> str:
    """Generate generic CLI SonarQube workflow."""
    coverage_enabled = bool(context.coverage_tools) and strategy.workflow_structure.coverage_reporting
    quality_gate = strategy.workflow_structure.quality_gate

    workflow = f"""name: SonarQube Analysis

on:
  push:
    branches:
      - main
      - master
      - develop
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  sonarqube:
    name: SonarQube Analysis
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Setup SonarQube Scanner
        uses: sonarsource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}

      - name: Run SonarQube Scanner
        run: |
          sonar-scanner \\
            -Dsonar.projectKey={strategy.project_key} \\
            -Dsonar.organization={strategy.organization_key} \\
            -Dsonar.host.url=https://sonarcloud.io \\
            -Dsonar.login=${{{{ secrets.SONAR_TOKEN }}}}
"""

    if coverage_enabled:
        workflow += """
      - name: Upload coverage reports
        uses: codecov/codecov-action@v4
        with:
          files: ./coverage.xml
          flags: unittests
          name: codecov-umbrella
"""

    if quality_gate:
        workflow += """
      - name: SonarQube Quality Gate check
        uses: sonarsource/sonarcloud-github-action@master
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
          SONAR_TOKEN: ${{{{ secrets.SONAR_TOKEN }}}}
        with:
          args: >
            -Dsonar.qualitygate.wait=true
"""

    return workflow

