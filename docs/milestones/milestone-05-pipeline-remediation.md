# Milestone 5: Pipeline Remediation

**Status**: Not Started  
**Priority**: P1 (High)  
**Estimated Effort**: 6-7 days  
**Depends On**: Milestone 4

## Overview

Implement the Remediation Agent that monitors pipeline executions, detects SonarQube-related failures, analyzes root causes using LLM, and automatically applies fixes. This milestone enables the system to self-heal integration failures and achieve high success rates.

## Goals

1. Implement Remediation Agent for pipeline monitoring and failure analysis
2. Monitor PR pipeline executions
3. Detect SonarQube-related failures
4. Analyze failures using LLM
5. Categorize failure types
6. Generate and apply fixes automatically
7. Support up to 5 refinement iterations
8. Use adaptive wait times

## Functional Requirements

### FR5: Pipeline Remediation (Agent 4: Remediation)

- **FR5.1**: Monitor PR pipeline executions
- **FR5.2**: Detect SonarQube-related failures
- **FR5.3**: Retrieve job logs for failed pipelines
- **FR5.4**: Analyze failures using LLM
- **FR5.5**: Categorize failure types (secret_missing, config_error, scanner_error, etc.)
- **FR5.6**: Generate fix recommendations
- **FR5.7**: Apply fixes to workflow files
- **FR5.8**: Support up to 5 refinement iterations
- **FR5.9**: Use adaptive wait times based on project characteristics
- **FR5.10**: Report success or failure after max iterations

**Failure Types**:
- **FR5.11**: Detect missing SONAR_TOKEN secret
- **FR5.12**: Detect configuration errors (project key, organization)
- **FR5.13**: Detect scanner installation issues
- **FR5.14**: Detect permission/authentication errors
- **FR5.15**: Detect network/connectivity issues

## Implementation Tasks

### 1. Pipeline Monitoring

**File**: `src/clients/github.py` (expand)

Add methods:
- `get_workflow_runs(repo: str, branch: str) -> list[dict]`
- `get_workflow_run(repo: str, run_id: int) -> dict`
- `get_job_logs(repo: str, job_id: int) -> str`
- `wait_for_workflow_completion(repo: str, run_id: int, timeout: int) -> str`

**File**: `src/tools/pipeline_monitoring.py` (new)

- `monitor_pipeline(client: GitHubClient, repo: str, pr_url: str) -> PipelineStatus`
- `check_pipeline_status(client: GitHubClient, repo: str, run_id: int) -> Literal["success", "failure", "in_progress", "cancelled"]`
- `get_failed_jobs(client: GitHubClient, repo: str, run_id: int) -> list[dict]`
- Adaptive wait times based on project size and complexity

**File**: `src/models/result.py` (expand)

- `PipelineStatus`: Model for pipeline status
  - `status: Literal["success", "failure", "in_progress", "cancelled"]`
  - `run_id: int | None`
  - `failed_jobs: list[dict]`
  - `logs: str | None`

### 2. Failure Detection

**File**: `src/tools/failure_detection.py` (new)

- `is_sonarqube_related_failure(logs: str) -> bool`
- `detect_failure_type(logs: str, job_name: str) -> FailureType`
- Check for SonarQube-specific error patterns:
  - Missing SONAR_TOKEN
  - Invalid project key
  - Invalid organization
  - Scanner installation failures
  - Authentication errors
  - Network errors

**File**: `src/models/result.py` (expand)

- `FailureType`: Enum for failure types
  - `SECRET_MISSING`
  - `CONFIG_ERROR`
  - `SCANNER_ERROR`
  - `AUTH_ERROR`
  - `NETWORK_ERROR`
  - `UNKNOWN`

- `FailureAnalysis`: Model for failure analysis
  - `failure_type: FailureType`
  - `error_message: str`
  - `log_excerpt: str`
  - `root_cause: str`
  - `suggested_fix: str`

### 3. Remediation Agent

**File**: `src/agents/remediation.py` (new)

Implement Remediation Agent:
- `RemediationAgent`: LLM agent for failure analysis and fixing
- System prompt describing remediation requirements
- Tools:
  - `analyze_failure(logs: str, failure_type: FailureType) -> FailureAnalysis`
  - `generate_fix(failure_analysis: FailureAnalysis, workflow_content: str) -> str`
  - `consult_expert_agent(question: str) -> ExpertResponse`
- Output type: `RemediationPlan`

**File**: `src/models/result.py` (expand)

- `RemediationPlan`: Model for remediation plan
  - `failure_analysis: FailureAnalysis`
  - `fixes: list[WorkflowFix]`
  - `confidence: float`
  - `explanation: str`

- `WorkflowFix`: Model for workflow fixes
  - `type: Literal["add_secret", "fix_config", "fix_scanner", "fix_path", "other"]`
  - `description: str`
  - `workflow_changes: dict[str, Any]`
  - `new_workflow_content: str | None`

### 4. Failure Analysis

**File**: `src/tools/failure_analysis.py` (new)

- `analyze_failure_logs(logs: str, context: RepositoryContext) -> FailureAnalysis`
- Use Remediation Agent to analyze failures
- Extract relevant error messages
- Identify root causes
- Suggest fixes

**File**: `src/tools/failure_patterns.py` (new)

- Common failure patterns:
  - `PATTERN_SECRET_MISSING`: "SONAR_TOKEN" not found
  - `PATTERN_INVALID_PROJECT_KEY`: Invalid project key
  - `PATTERN_INVALID_ORG`: Invalid organization
  - `PATTERN_SCANNER_NOT_FOUND`: Scanner not found
  - `PATTERN_AUTH_ERROR`: Authentication failed
  - `PATTERN_NETWORK_ERROR`: Network/connectivity issues

### 5. Fix Generation

**File**: `src/tools/fix_generation.py` (new)

- `generate_fix(failure_analysis: FailureAnalysis, workflow_content: str, strategy: SonarQubeStrategy) -> WorkflowFix`
- Use Remediation Agent to generate fixes
- Apply fixes to workflow content
- Validate fixed workflow

**File**: `src/tools/fix_applicators.py` (new)

- `apply_secret_fix(workflow: str) -> str`: Add missing secret reference
- `apply_config_fix(workflow: str, project_key: str, org_key: str) -> str`: Fix configuration
- `apply_scanner_fix(workflow: str, scanner_type: str) -> str`: Fix scanner installation
- `apply_path_fix(workflow: str, correct_paths: dict[str, str]) -> str`: Fix path issues

### 6. Fix Application

**File**: `src/clients/github.py` (expand)

Add methods:
- `update_file(repo: str, path: str, content: str, branch: str, message: str, sha: str) -> bool`
- `get_file_sha(repo: str, path: str, branch: str) -> str | None`

**File**: `src/tools/fix_application.py` (new)

- `apply_fix_to_repository(client: GitHubClient, repo: str, branch: str, fix: WorkflowFix) -> bool`
- Update workflow file with fixes
- Create commit with fix description
- Handle file update errors

### 7. Remediation Graph

**File**: `src/graphs/remediation_graph.py` (new)

Create graph for remediation workflow:
- `MonitorPipeline` node
- `CheckStatus` node
- `DetectFailure` node
- `AnalyzeFailure` node
- `GenerateFix` node
- `ApplyFix` node
- `MonitorPipeline` node (loop back)

**File**: `src/models/repository.py` (expand)

- `RemediationState`: State for remediation workflow
  - `pr_url: str`
  - `workflow_path: str`
  - `iteration_count: int`
  - `max_iterations: int = 5`
  - `failure_history: list[FailureAnalysis]`
  - `current_fix: WorkflowFix | None`

### 8. Adaptive Wait Times

**File**: `src/tools/wait_calculation.py` (new)

- `calculate_wait_time(context: RepositoryContext, iteration: int) -> int`
- Base wait time on:
  - Project size (number of files)
  - Build system complexity
  - Previous iteration results
  - Typical pipeline duration
- Exponential backoff for retries

### 9. Iteration Management

**File**: `src/tools/iteration_management.py` (new)

- `should_continue_remediation(state: RemediationState) -> bool`
- Check iteration count
- Check for repeated failures
- Check for progress

**File**: `src/models/result.py` (expand)

- `RemediationResult`: Model for final remediation result
  - `success: bool`
  - `iterations: int`
  - `final_status: Literal["success", "failure", "max_iterations"]`
  - `failure_history: list[FailureAnalysis]`
  - `applied_fixes: list[WorkflowFix]`

### 10. Expert Agent Integration

**File**: `src/agents/remediation.py` (expand)

- Remediation Agent can consult Expert Agent for:
  - Error message explanations
  - Best practices for fixes
  - Scanner-specific troubleshooting
  - Configuration validation

### 11. CLI Integration

**File**: `src/cli/main.py` (expand)

Add commands:
- `remediate <pr_url>`: Start remediation for a PR
- `--max-iterations`: Set max iterations (default: 5)
- `--wait-timeout`: Set wait timeout for pipeline completion

## Acceptance Criteria

- ✅ Successfully monitors pipeline executions
- ✅ Accurately identifies SonarQube-related failures
- ✅ Correctly analyzes root causes using LLM
- ✅ Categorizes failure types correctly
- ✅ Generates effective fixes
- ✅ Applies fixes to workflow files
- ✅ Supports up to 5 refinement iterations
- ✅ Uses adaptive wait times
- ✅ Stops after max iterations or success
- ✅ Achieves 90%+ remediation success rate
- ✅ Handles all failure types (FR5.11-FR5.15)
- ✅ All tests pass with 80%+ code coverage

## Testing Strategy

### Unit Tests

- Test failure detection for each failure type
- Test failure analysis logic
- Test fix generation
- Test fix application
- Test iteration management
- Test wait time calculation

### Integration Tests

- Test full remediation workflow with mocked GitHub API
- Test multiple iteration scenarios
- Test success and failure paths
- Test expert agent consultation

### Test Scenarios

- Missing SONAR_TOKEN secret → should add secret reference
- Invalid project key → should fix configuration
- Scanner installation failure → should fix scanner setup
- Authentication error → should fix token/credentials
- Network error → should retry or suggest fixes
- Max iterations reached → should report failure

## Dependencies

- Milestone 4 (Implementation)
- Expert Agent (Milestone 3)
- GitHub API access
- LLM access for failure analysis

## Success Metrics

- Remediation success rate: 90%+ of failures fixed
- Average iterations to fix: < 3 iterations
- Failure detection accuracy: 95%+ correct identification
- Fix application success rate: 95%+ successful applications
- Time to remediation: < 10 minutes per failure

## Out of Scope

- Remediation for non-SonarQube failures
- Advanced failure pattern learning
- Predictive failure detection
- Multi-file fixes
- Cross-repository remediation

## Notes

- Remediation Agent should consult Expert Agent for complex failures
- Fixes should be minimal and targeted
- Iteration limit prevents infinite loops
- Adaptive wait times improve efficiency
- Failure history helps avoid repeated mistakes
- All fixes should be validated before application


