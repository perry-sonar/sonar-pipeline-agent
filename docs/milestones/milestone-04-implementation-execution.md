# Milestone 4: Implementation & Execution

**Status**: Not Started  
**Priority**: P0 (Critical)  
**Estimated Effort**: 5-6 days  
**Depends On**: Milestone 3

## Overview

Implement the Executor Agent that executes integration strategies by generating CI/CD workflow files, creating branches, managing secrets, and opening pull requests. This milestone enables the system to actually implement SonarQube integrations in repositories.

## Goals

1. Implement Executor Agent for workflow generation and PR creation
2. Generate valid GitHub Actions workflow YAML files
3. Create branches and commit workflow files
4. Manage secrets (SONAR_TOKEN) in repositories
5. Open pull requests with professional titles and descriptions
6. Support dry-run mode for preview
7. Handle existing PRs appropriately

## Functional Requirements

### FR4: Implementation Execution (Agent 3: Executor)

- **FR4.1**: Generate CI/CD workflow files (YAML)
- **FR4.2**: Create appropriately named branches
- **FR4.3**: Generate professional PR titles and descriptions
- **FR4.4**: Create or update workflow files in repository
- **FR4.5**: Create SONAR_TOKEN secret in repository
- **FR4.6**: Open pull request with integration changes
- **FR4.7**: Handle existing PRs (update vs create new)
- **FR4.8**: Track created files for remediation
- **FR4.9**: Support dry-run mode (preview without creating PRs)

**Workflow Requirements**:
- **FR4.10**: Use `ubuntu-latest` runner for consistency
- **FR4.11**: Use forward slashes (/) for all paths
- **FR4.12**: Create exactly ONE workflow file: `.github/workflows/sonarcloud.yml`
- **FR4.13**: Include proper caching for performance
- **FR4.14**: Include quality gate checks
- **FR4.15**: Include coverage reporting if test frameworks detected

## Implementation Tasks

### 1. Workflow Generation

**File**: `src/tools/workflow_generator.py` (new)

- `generate_workflow(strategy: SonarQubeStrategy, context: RepositoryContext) -> str`
- Generate GitHub Actions workflow YAML
- Support all scanner types:
  - `dotnet-sonarscanner`: .NET scanner workflow
  - `maven-sonarscanner`: Maven scanner workflow
  - `sonarqube-scan-action`: JavaScript/TypeScript workflow
  - `sonar-scanner-cli`: Generic CLI scanner workflow
- Include:
  - Proper triggers (push, pull_request)
  - Caching for dependencies
  - Quality gate checks
  - Coverage reporting (if test frameworks detected)
  - Proper secret references

**File**: `src/tools/workflow_templates.py` (new)

- Template functions for each scanner type
- `generate_dotnet_workflow(strategy, context) -> str`
- `generate_maven_workflow(strategy, context) -> str`
- `generate_nodejs_workflow(strategy, context) -> str`
- `generate_cli_workflow(strategy, context) -> str`
- All templates follow FR4.10-FR4.15 requirements

**File**: `src/tools/yaml_validation.py` (new)

- `validate_workflow_yaml(yaml_content: str) -> tuple[bool, str]`
- Validate YAML syntax
- Validate GitHub Actions workflow structure
- Return validation errors if any

### 2. Executor Agent

**File**: `src/agents/executor.py` (new)

Implement Executor Agent:
- `ExecutorAgent`: LLM agent for execution
- System prompt describing execution requirements
- Tools:
  - `generate_workflow(strategy, context) -> str`
  - `create_branch(repo, branch_name) -> bool`
  - `create_pr(repo, branch, title, description) -> str`
- Output type: `ExecutionResult`

**File**: `src/models/result.py` (expand)

- `ExecutionResult`: Model for execution results
  - `success: bool`
  - `pr_url: str | None`
  - `branch_name: str | None`
  - `workflow_path: str | None`
  - `errors: list[str]`

### 3. Branch Management

**File**: `src/clients/github.py` (expand)

Add methods:
- `create_branch(repo: str, branch_name: str, base_branch: str = "main") -> bool`
- `branch_exists(repo: str, branch_name: str) -> bool`
- `get_default_branch(repo: str) -> str`

**File**: `src/tools/branch_management.py` (new)

- `generate_branch_name(repo_name: str) -> str`
  - Format: `sonarqube-integration-{timestamp}` or `add-sonarqube`
- `ensure_branch_exists(client: GitHubClient, repo: str, branch_name: str) -> bool`
- Handle branch name conflicts

### 4. File Management

**File**: `src/clients/github.py` (expand)

Add methods:
- `create_file(repo: str, path: str, content: str, branch: str, message: str) -> bool`
- `file_exists(repo: str, path: str, branch: str) -> bool`
- `get_file_content(repo: str, path: str, branch: str) -> str | None`

**File**: `src/tools/file_management.py` (new)

- `create_workflow_file(client: GitHubClient, repo: str, workflow_content: str, branch: str) -> bool`
- Ensure `.github/workflows/` directory exists
- Create `sonarcloud.yml` file
- Handle file creation errors

### 5. Secret Management

**File**: `src/clients/github.py` (expand)

Add methods:
- `create_secret(repo: str, secret_name: str, secret_value: str) -> bool`
- `secret_exists(repo: str, secret_name: str) -> bool`
- Use GitHub Secrets API
- Handle permission errors

**File**: `src/tools/secret_management.py` (new)

- `ensure_secret_exists(client: GitHubClient, repo: str, secret_name: str, secret_value: str) -> bool`
- Create secret if it doesn't exist
- Update secret if it exists (optional)
- Validate secret name and value

### 6. Pull Request Creation

**File**: `src/clients/github.py` (expand)

Add methods:
- `create_pull_request(repo: str, title: str, body: str, head: str, base: str) -> str | None`
- `get_existing_pr(repo: str, head: str, base: str) -> dict | None`
- `update_pull_request(pr_number: int, repo: str, title: str, body: str) -> bool`

**File**: `src/tools/pr_management.py` (new)

- `generate_pr_title(context: RepositoryContext, strategy: SonarQubeStrategy) -> str`
  - Format: "Add SonarQube integration" or similar
- `generate_pr_description(context: RepositoryContext, strategy: SonarQubeStrategy) -> str`
  - Include:
    - What was added
    - Scanner type used
    - Configuration details
    - Next steps
- `create_or_update_pr(client: GitHubClient, repo: str, branch: str, title: str, description: str) -> str | None`
- Handle existing PRs (update vs create new)

### 7. Executor Graph

**File**: `src/graphs/executor_graph.py` (new)

Create graph for execution workflow:
- `GenerateWorkflow` node
- `ValidateWorkflow` node
- `CreateBranch` node
- `CreateWorkflowFile` node
- `CreateSecret` node
- `CreatePullRequest` node

**File**: `src/models/repository.py` (expand)

- `ExecutorState`: State for executor workflow
  - `strategy: SonarQubeStrategy`
  - `repository_context: RepositoryContext`
  - `workflow_content: str | None`
  - `branch_name: str | None`
  - `pr_url: str | None`
  - `dry_run: bool`

### 8. Dry-Run Mode

**File**: `src/tools/dry_run.py` (new)

- `preview_execution(strategy: SonarQubeStrategy, context: RepositoryContext) -> ExecutionPreview`
- Generate workflow content without creating files
- Show what would be created
- Validate workflow before execution

**File**: `src/models/result.py` (expand)

- `ExecutionPreview`: Model for dry-run preview
  - `workflow_content: str`
  - `branch_name: str`
  - `pr_title: str`
  - `pr_description: str`
  - `secrets_to_create: list[str]`

### 9. Error Handling

**File**: `src/tools/execution_errors.py` (new)

- Handle common errors:
  - Permission denied (secrets, branches)
  - File already exists
  - Invalid YAML
  - API rate limits
  - Network errors
- Provide clear error messages
- Suggest fixes where possible

### 10. CLI Integration

**File**: `src/cli/main.py` (expand)

Add commands:
- `execute <repo>`: Execute integration for a repository
- `--dry-run`: Preview without creating PR
- `--branch-name`: Specify branch name
- `--update-existing`: Update existing PR if found

## Acceptance Criteria

- ✅ Generates valid YAML workflow files for all scanner types
- ✅ Creates exactly ONE workflow file: `.github/workflows/sonarcloud.yml`
- ✅ Uses `ubuntu-latest` runner
- ✅ Uses forward slashes for all paths
- ✅ Includes proper caching, quality gates, and coverage reporting
- ✅ Successfully creates branches with appropriate names
- ✅ Successfully creates SONAR_TOKEN secret
- ✅ Opens pull requests with professional titles and descriptions
- ✅ Handles existing PRs appropriately (update vs create new)
- ✅ Dry-run mode works correctly
- ✅ Tracks created files for remediation
- ✅ Handles errors gracefully (permissions, API limits, etc.)
- ✅ Execution completes in < 1 minute per repository
- ✅ All tests pass with 80%+ code coverage

## Testing Strategy

### Unit Tests

- Test workflow generation for each scanner type
- Test YAML validation
- Test branch name generation
- Test PR title/description generation
- Test secret management
- Test error handling

### Integration Tests

- Test full execution workflow with mocked GitHub API
- Test dry-run mode
- Test existing PR handling
- Test error scenarios

### Test Scenarios

- Execute integration for .NET project
- Execute integration for Java Maven project
- Execute integration for JavaScript project
- Execute integration for Python project
- Dry-run mode shows correct preview
- Handle permission errors gracefully
- Handle existing PRs correctly

## Dependencies

- Milestone 3 (Strategy Planning)
- GitHub API access with appropriate permissions
- SonarQube token for secret creation

## Success Metrics

- Workflow generation success rate: 100%
- YAML validation: 100% valid workflows
- PR creation success rate: 95%+
- Execution time: < 1 minute per repository
- Error handling: Clear messages for all failure scenarios

## Out of Scope

- GitLab, Azure DevOps, Bitbucket execution (future milestone)
- Advanced workflow customization
- Multi-file changes
- Commit message customization
- PR review assignment

## Notes

- Focus on GitHub Actions first
- Workflow templates should be comprehensive but follow best practices
- Secret management requires appropriate GitHub permissions
- Dry-run mode is critical for user confidence
- Error messages should be actionable
- Track all created files for remediation in next milestone


