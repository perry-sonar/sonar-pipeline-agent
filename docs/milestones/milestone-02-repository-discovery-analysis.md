# Milestone 2: Repository Discovery & Analysis

**Status**: Not Started  
**Priority**: P0 (Critical)  
**Estimated Effort**: 4-5 days  
**Depends On**: Milestone 1

## Overview

Implement repository discovery from CI/CD platforms and deep repository analysis using the Scanner Agent. This milestone enables the system to find repositories, filter out those with existing SonarQube integration, clone repositories, and perform comprehensive analysis to create a `RepositoryContext`.

## Goals

1. Implement repository discovery from GitHub (and prepare for other platforms)
2. Detect existing SonarQube integrations
3. Filter repositories without integration
4. Implement repository cloning (shallow clones)
5. Build Scanner Agent with comprehensive analysis capabilities
6. Create complete `RepositoryContext` objects
7. Set up basic graph orchestration structure

## Functional Requirements

### FR1: Repository Discovery and Filtering

- **FR1.1**: List repositories from GitHub organizations or users
- **FR1.5**: Identify projects in repositories
- **FR1.6**: Detect existing SonarQube integration in repositories
- **FR1.7**: Filter repositories & projects without SonarQube integration
- **FR1.8**: Support interactive repository & project selection
- **FR1.9**: Support batch processing of all repositories & projects

### FR2: Repository Analysis (Agent 1: Scanner)

- **FR2.1**: Clone repositories (shallow clones for performance)
- **FR2.2**: Detect programming languages in repositories & projects
- **FR2.3**: Identify build systems (Maven, Gradle, npm, dotnet, etc.)
- **FR2.4**: Detect test frameworks
- **FR2.5**: Identify code coverage tools
- **FR2.6**: Analyze existing CI/CD files
- **FR2.7**: Detect project structure (monorepo, multi-module, single module)
- **FR2.8**: Identify dependencies and versions
- **FR2.9**: Extract repository metadata (description, topics, etc.)
- **FR2.10**: Create comprehensive RepositoryContext object

## Implementation Tasks

### 1. Repository Discovery

**File**: `src/clients/github.py` (expand)

Add methods to `GitHubClient`:
- `list_organization_repos(org: str) -> list[dict]`
- `list_user_repos(username: str) -> list[dict]`
- `get_repository(full_name: str) -> dict`
- Handle pagination for large organizations
- Handle API rate limits gracefully

**File**: `src/tools/repository_discovery.py` (new)

- `discover_repositories(config: AgentConfig) -> list[RepositoryInfo]`
- `filter_existing_integrations(repos: list[RepositoryInfo]) -> list[RepositoryInfo]`
- `detect_sonarqube_integration(repo: RepositoryInfo) -> bool`
  - Check for `.github/workflows/sonarcloud.yml` or similar
  - Check for SonarQube configuration in CI files
  - Check repository topics/description for SonarQube keywords

**File**: `src/models/repository.py` (expand)

- `RepositoryInfo`: Model for discovered repositories
  - `name: str`
  - `full_name: str`
  - `url: str`
  - `default_branch: str`
  - `has_sonarqube: bool`
  - `ci_provider: str`

### 2. Repository Cloning

**File**: `src/tools/repository_cloning.py` (new)

- `clone_repository(url: str, target_path: Path, shallow: bool = True) -> Path`
- `cleanup_repository(path: Path) -> None`
- Use `git` command-line tool or `pygit2` library
- Implement shallow clone (depth=1) for performance
- Handle clone errors gracefully

### 3. Language Detection

**File**: `src/tools/language_detection.py` (new)

- `detect_languages(repo_path: Path) -> list[str]`
- Analyze file extensions
- Check for language-specific files (e.g., `package.json`, `pom.xml`, `*.csproj`)
- Use heuristics and file patterns
- Support: Python, JavaScript/TypeScript, Java, C#, Go, Rust, etc.

### 4. Build System Detection

**File**: `src/tools/build_system_detection.py` (new)

- `detect_build_systems(repo_path: Path, languages: list[str]) -> list[str]`
- Check for:
  - Maven: `pom.xml`
  - Gradle: `build.gradle`, `build.gradle.kts`
  - npm/yarn: `package.json`, `yarn.lock`
  - .NET: `*.csproj`, `*.sln`, `*.fsproj`
  - Python: `setup.py`, `pyproject.toml`, `requirements.txt`
  - Go: `go.mod`
  - Rust: `Cargo.toml`

### 5. Test Framework Detection

**File**: `src/tools/test_framework_detection.py` (new)

- `detect_test_frameworks(repo_path: Path, languages: list[str]) -> list[str]`
- Check for:
  - JUnit, TestNG (Java)
  - pytest, unittest (Python)
  - Jest, Mocha (JavaScript)
  - xUnit, NUnit (.NET)
  - Go testing package
  - Other common frameworks

### 6. Coverage Tool Detection

**File**: `src/tools/coverage_detection.py` (new)

- `detect_coverage_tools(repo_path: Path, languages: list[str]) -> list[str]`
- Check for:
  - JaCoCo (Java)
  - Coverage.py (Python)
  - Istanbul/NYC (JavaScript)
  - Coverlet (.NET)
  - gocov (Go)

### 7. CI/CD Analysis

**File**: `src/tools/ci_analysis.py` (new)

- `analyze_ci_files(repo_path: Path) -> list[str]`
- Detect existing CI/CD files:
  - `.github/workflows/*.yml`
  - `.gitlab-ci.yml`
  - `azure-pipelines.yml`
  - `bitbucket-pipelines.yml`
- Extract workflow structure and steps
- Identify existing SonarQube steps

### 8. Project Structure Detection

**File**: `src/tools/project_structure_detection.py` (new)

- `detect_project_structure(repo_path: Path) -> Literal["monorepo", "multi-module", "single-module"]`
- Analyze directory structure
- Check for multiple build files
- Identify module boundaries
- Detect monorepo patterns (lerna, yarn workspaces, etc.)

### 9. Dependency Analysis

**File**: `src/tools/dependency_analysis.py` (new)

- `extract_dependencies(repo_path: Path, build_systems: list[str]) -> dict[str, str]`
- Parse dependency files:
  - `package.json` for Node.js
  - `pom.xml` for Maven
  - `build.gradle` for Gradle
  - `*.csproj` for .NET
  - `requirements.txt` or `pyproject.toml` for Python
- Extract key dependencies and versions

### 10. Scanner Agent

**File**: `src/agents/scanner.py` (new)

Implement Scanner Agent using pydantic-ai:
- `ScannerAgent`: Agent for repository analysis
- System prompt describing analysis requirements
- Tools for each analysis step
- Output type: `RepositoryContext`

**File**: `src/graphs/scanner_graph.py` (new)

Create graph for scanner workflow:
- `CloneRepository` node
- `DetectLanguages` node
- `DetectBuildSystems` node
- `DetectTestFrameworks` node
- `DetectCoverageTools` node
- `AnalyzeCI` node
- `DetectProjectStructure` node
- `ExtractDependencies` node
- `CreateRepositoryContext` node

**File**: `src/models/repository.py` (expand)

Complete `RepositoryContext` model:
- `name: str`
- `full_name: str`
- `languages: list[str]`
- `build_systems: list[str]`
- `test_frameworks: list[str]`
- `coverage_tools: list[str]`
- `project_structure: Literal["monorepo", "multi-module", "single-module"]`
- `ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"]`
- `existing_ci_files: list[str]`
- `dependencies: dict[str, str]`
- `metadata: dict[str, Any]`

### 11. CLI Integration

**File**: `src/cli/main.py` (expand)

Add commands:
- `discover`: Discover repositories from GitHub
- `analyze <repo>`: Analyze a single repository
- `--interactive`: Interactive repository selection
- `--filter-existing`: Filter out repositories with existing integration

## Acceptance Criteria

- ✅ Successfully discovers repositories from GitHub organizations/users
- ✅ Correctly identifies repositories with existing SonarQube integration
- ✅ Filters out repositories that already have integration
- ✅ Clones repositories using shallow clones (< 2 minutes for typical repos)
- ✅ Accurately identifies all languages in repository
- ✅ Correctly detects build systems
- ✅ Identifies test frameworks and coverage tools
- ✅ Detects project structure (monorepo, multi-module, single-module)
- ✅ Extracts dependencies and versions
- ✅ Creates comprehensive `RepositoryContext` objects
- ✅ Handles edge cases (empty repos, unusual structures)
- ✅ Analysis completes in < 2 minutes for typical repositories (< 1000 files)
- ✅ Handles API rate limits gracefully
- ✅ All tests pass with 80%+ code coverage

## Testing Strategy

### Unit Tests

- Test each analysis function independently
- Test language detection with various repository types
- Test build system detection
- Test project structure detection
- Test dependency extraction

### Integration Tests

- Test full repository analysis workflow
- Test repository discovery with mocked GitHub API
- Test cloning and cleanup
- Test graph execution

### Test Fixtures

- Create test repositories with various structures
- Mock GitHub API responses
- Provide sample repository structures for testing

## Dependencies

- Milestone 1 (Foundation)
- pydantic-ai (for Scanner Agent)
- pydantic-graph (for graph orchestration)
- git (for cloning) or pygit2
- Additional analysis libraries as needed

## Success Metrics

- Repository discovery works for organizations with 100+ repos
- Analysis accuracy: 95%+ correct language detection
- Analysis accuracy: 95%+ correct build system detection
- Analysis completes in < 2 minutes for typical repos
- Zero false positives for existing SonarQube integration detection

## Out of Scope

- GitLab, Azure DevOps, Bitbucket discovery (future milestone)
- Advanced monorepo analysis
- Historical analysis
- Multi-branch analysis

## Notes

- Focus on GitHub first, design for extensibility to other platforms
- Shallow clones are critical for performance
- Analysis functions should be pure and testable
- Scanner Agent should use tools for each analysis step
- Graph structure allows for parallel analysis steps where possible


