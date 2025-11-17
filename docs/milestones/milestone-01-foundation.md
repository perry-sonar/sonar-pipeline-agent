# Milestone 1: Foundation & Infrastructure Setup

**Status**: Not Started  
**Priority**: P0 (Critical)  
**Estimated Effort**: 2-3 days

## Overview

Establish the foundational infrastructure, project structure, configuration management, and core data models required for the SonarQube Pipeline Agent. This milestone sets up the development environment, defines core data structures, and implements basic validation and configuration handling.

## Goals

1. Set up project structure following architecture guidelines
2. Define core Pydantic models for data validation
3. Implement configuration management via environment variables
4. Create basic CLI structure with Click
5. Implement preflight checks for connectivity and authentication
6. Set up Docker containerization
7. Establish testing infrastructure

## Functional Requirements

### FR10: Preflight Checks (Partial)

- **FR10.1**: Verify SonarQube/SonarCloud connectivity
- **FR10.2**: Validate SONAR_TOKEN authentication
- **FR10.3**: Verify organization/project access
- **FR10.4**: Validate CI provider tokens (GitHub only for this milestone)
- **FR10.5**: Check LLM provider connectivity
- **FR10.6**: Report warnings and errors

## Implementation Tasks

### 1. Project Structure Setup

Create the following directory structure:

```
src/
├── models/
│   ├── __init__.py
│   ├── repository.py
│   ├── strategy.py
│   ├── result.py
│   └── config.py
├── clients/
│   ├── __init__.py
│   ├── base.py
│   ├── github.py
│   └── sonarqube.py
├── cli/
│   ├── __init__.py
│   └── main.py
└── utils/
    ├── __init__.py
    └── validation.py
```

### 2. Core Data Models

**File**: `src/models/config.py`

- `AgentConfig`: Configuration model with environment variable loading
  - SonarQube URL and token
  - CI provider tokens (GitHub)
  - LLM provider configuration
  - Organization/project keys
  - Parallel processing settings

**File**: `src/models/repository.py`

- `RepositoryContext`: Basic structure (will be expanded in Milestone 2)
  - `name: str`
  - `full_name: str`
  - `ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"]`
  - `metadata: dict[str, Any]`

**File**: `src/models/strategy.py`

- `SonarQubeStrategy`: Basic structure (will be expanded in Milestone 3)
  - `scanner_type: Literal[...]`
  - `project_key: str`
  - `organization_key: str`

**File**: `src/models/result.py`

- `IntegrationResult`: Result tracking model
  - `repository: str`
  - `success: bool`
  - `errors: list[str]`
  - `pr_url: str | None`

### 3. Configuration Management

**File**: `src/models/config.py`

Implement `AgentConfig` Pydantic model that:
- Loads from environment variables
- Validates required fields
- Provides default values where appropriate
- Supports both SonarQube Server and SonarCloud

**Environment Variables**:
- `SONAR_TOKEN`: SonarQube/SonarCloud authentication token
- `SONAR_URL`: SonarQube server URL (optional for SonarCloud)
- `SONAR_ORGANIZATION`: Organization key
- `GITHUB_TOKEN`: GitHub personal access token
- `LLM_PROVIDER`: LLM provider (openrouter, openai, anthropic)
- `LLM_API_KEY`: LLM API key
- `LLM_MODEL`: Model identifier
- `MAX_PARALLEL_WORKERS`: Number of parallel workers (default: 4)

### 4. API Clients (Basic)

**File**: `src/clients/base.py`

- Abstract base client class with common functionality
- Retry logic with exponential backoff
- Rate limiting support
- Error handling

**File**: `src/clients/sonarqube.py`

- `SonarQubeClient`: Basic client for SonarQube API
- Methods:
  - `verify_connectivity() -> bool`
  - `verify_token() -> bool`
  - `verify_organization_access(org_key: str) -> bool`

**File**: `src/clients/github.py`

- `GitHubClient`: Basic client for GitHub API
- Methods:
  - `verify_token() -> bool`
  - `get_user() -> dict`

### 5. Preflight Checks

**File**: `src/utils/validation.py`

Implement `PreflightChecker` class with methods:
- `check_sonarqube_connectivity() -> PreflightResult`
- `check_sonarqube_authentication() -> PreflightResult`
- `check_organization_access() -> PreflightResult`
- `check_github_authentication() -> PreflightResult`
- `check_llm_connectivity() -> PreflightResult`
- `run_all_checks() -> list[PreflightResult]`

**File**: `src/models/result.py`

- `PreflightResult`: Model for preflight check results
  - `check_name: str`
  - `success: bool`
  - `message: str`
  - `error: str | None`

### 6. CLI Structure

**File**: `src/cli/main.py`

Implement basic Click CLI with:
- `--version`: Show version
- `--config`: Show configuration (masked secrets)
- `--preflight`: Run preflight checks only
- `--dry-run`: Enable dry-run mode flag

### 7. Docker Setup

**File**: `Dockerfile`

- Multi-stage build
- Python 3.9+ base image
- Install dependencies via `uv`
- Set up working directory
- Configure entrypoint

**File**: `docker-compose.yml` (optional)

- Development environment setup
- Volume mounts for local development

### 8. Testing Infrastructure

**File**: `tests/conftest.py`

- Pytest fixtures for:
  - Mock configuration
  - Mock API clients
  - Temporary directories
  - Test repositories

**File**: `tests/test_config.py`

- Test configuration loading
- Test environment variable parsing
- Test validation

**File**: `tests/test_preflight.py`

- Test preflight checks with mocked APIs
- Test error handling
- Test warning reporting

**File**: `tests/test_clients.py`

- Test SonarQube client
- Test GitHub client
- Test retry logic
- Test rate limiting

## Acceptance Criteria

- ✅ Project structure matches architecture guidelines
- ✅ All core Pydantic models defined and validated
- ✅ Configuration loads from environment variables correctly
- ✅ Preflight checks validate all required credentials
- ✅ Preflight checks report clear error messages
- ✅ Preflight checks prevent execution if critical checks fail
- ✅ CLI structure is functional with basic commands
- ✅ Docker container builds successfully
- ✅ All tests pass with 80%+ code coverage
- ✅ Code follows functional programming style
- ✅ All functions have type hints
- ✅ Modules are < 300 lines, functions are < 20 lines

## Testing Strategy

### Unit Tests

- Test each Pydantic model validation
- Test configuration loading with various environment variable combinations
- Test preflight checks with mocked API responses
- Test error handling and edge cases

### Integration Tests

- Test preflight checks against real SonarQube instance (optional, can use mocks)
- Test Docker container builds and runs
- Test CLI commands with mocked dependencies

### Test Coverage Requirements

- Minimum 80% code coverage
- All error paths tested
- All validation logic tested

## Dependencies

- Python 3.9+
- pydantic
- click
- httpx
- pytest
- uv (for package management)

## Success Metrics

- All preflight checks pass with valid credentials
- Configuration validation catches invalid inputs
- Clear error messages for all failure scenarios
- Docker container runs successfully
- Test suite passes with 80%+ coverage

## Out of Scope

- Repository discovery (Milestone 2)
- Repository analysis (Milestone 2)
- Agent implementations (Milestones 3-5)
- Graph orchestration (Milestone 2+)
- Multi-platform support beyond GitHub (future milestones)

## Notes

- This milestone focuses on infrastructure only
- API clients are basic implementations - will be expanded in later milestones
- Preflight checks are critical for early failure detection
- Configuration model should be extensible for future features


