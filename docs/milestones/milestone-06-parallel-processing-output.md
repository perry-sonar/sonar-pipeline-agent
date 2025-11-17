# Milestone 6: Parallel Processing & Output

**Status**: Not Started  
**Priority**: P1 (High)  
**Estimated Effort**: 3-4 days  
**Depends On**: Milestones 1-5

## Overview

Implement parallel processing for multiple repositories and comprehensive output/reporting. This milestone enables efficient batch processing and provides detailed execution summaries in multiple formats.

## Goals

1. Implement parallel processing with async/await
2. Support configurable number of parallel workers
3. Handle errors in parallel execution gracefully
4. Provide progress updates
5. Implement comprehensive output and reporting
6. Support JSON and Markdown output formats
7. Provide human-readable progress messages

## Functional Requirements

### FR9: Parallel Processing

- **FR9.1**: Support configurable number of parallel workers
- **FR9.2**: Thread-safe result accumulation
- **FR9.3**: Handle errors in parallel execution gracefully
- **FR9.4**: Provide progress updates for parallel operations
- **FR9.5**: Support disabling parallel processing

### FR11: Output and Reporting

- **FR11.1**: Output JSON summary of results
- **FR11.2**: Include preflight check results
- **FR11.3**: Include repository analysis details
- **FR11.4**: Include integration strategy
- **FR11.5**: Include implementation results
- **FR11.6**: Include PR/MR URLs
- **FR11.7**: Include remediation results
- **FR11.8**: Support markdown and JSON output formats
- **FR11.9**: Provide human-readable progress messages to stderr

## Implementation Tasks

### 1. Parallel Processing Infrastructure

**File**: `src/utils/parallel.py` (new)

- `process_repositories_parallel(repositories: list[str], config: AgentConfig, max_workers: int) -> list[IntegrationResult]`
- Use `asyncio.Semaphore` for concurrency control
- Use `asyncio.gather` for parallel execution
- Handle errors without affecting other repositories

**File**: `src/utils/semaphore.py` (new)

- `RateLimitedSemaphore`: Semaphore with rate limiting
- Control concurrent API calls
- Respect API rate limits
- Support configurable limits

**File**: `src/models/config.py` (expand)

- `max_parallel_workers: int = 4`: Configurable worker count
- `enable_parallel: bool = True`: Enable/disable parallel processing

### 2. Orchestrator for Parallel Execution

**File**: `src/orchestrator/parallel_orchestrator.py` (new)

- `ParallelOrchestrator`: Orchestrates parallel repository processing
- Methods:
  - `process_repositories(repositories: list[str]) -> list[IntegrationResult]`
  - `process_single_repository(repo: str) -> IntegrationResult`
- Manages worker pool
- Tracks progress
- Aggregates results

**File**: `src/orchestrator/result_aggregator.py` (new)

- `ResultAggregator`: Thread-safe result accumulation
- Methods:
  - `add_result(result: IntegrationResult) -> None`
  - `get_results() -> list[IntegrationResult]`
  - `get_summary() -> ExecutionSummary`
- Thread-safe operations
- Progress tracking

### 3. Progress Reporting

**File**: `src/utils/progress.py` (new)

- `ProgressReporter`: Reports progress during parallel execution
- Methods:
  - `start(total: int) -> None`
  - `update(current: int, message: str) -> None`
  - `complete() -> None`
- Human-readable progress messages to stderr
- Progress bar or percentage display
- Per-repository status updates

**File**: `src/models/result.py` (expand)

- `ProgressUpdate`: Model for progress updates
  - `current: int`
  - `total: int`
  - `repository: str`
  - `status: Literal["analyzing", "strategizing", "executing", "remediating", "complete", "error"]`
  - `message: str`

### 4. Error Handling in Parallel Execution

**File**: `src/utils/error_handling.py` (expand)

- `handle_parallel_error(repo: str, error: Exception) -> IntegrationResult`
- Create error result without affecting other repositories
- Log errors appropriately
- Include error details in result

**File**: `src/models/result.py` (expand)

- `IntegrationResult`: Already includes `errors: list[str]`
- Ensure error results are properly formatted
- Include error context

### 5. Execution Summary Model

**File**: `src/models/result.py` (expand)

- `ExecutionSummary`: Comprehensive execution summary
  - `total_repositories: int`
  - `successful: int`
  - `failed: int`
  - `skipped: int`
  - `preflight_results: list[PreflightResult]`
  - `results: list[IntegrationResult]`
  - `start_time: datetime`
  - `end_time: datetime`
  - `duration_seconds: float`
  - `statistics: ExecutionStatistics`

- `ExecutionStatistics`: Statistics about execution
  - `average_analysis_time: float`
  - `average_strategy_time: float`
  - `average_execution_time: float`
  - `average_remediation_iterations: float`
  - `scanner_distribution: dict[str, int]`
  - `failure_type_distribution: dict[str, int]`

### 6. JSON Output Format

**File**: `src/output/json_formatter.py` (new)

- `format_json_summary(summary: ExecutionSummary) -> str`
- Format complete execution summary as JSON
- Include all details:
  - Preflight check results
  - Repository analysis details
  - Integration strategies
  - Implementation results
  - PR URLs
  - Remediation results
- Pretty-print JSON with indentation
- Handle None values appropriately

**File**: `src/output/formatters.py` (new)

- `OutputFormatter`: Base class for output formatters
- `JSONFormatter`: JSON output formatter
- `MarkdownFormatter`: Markdown output formatter
- `format_output(summary: ExecutionSummary, format: Literal["json", "markdown"]) -> str`

### 7. Markdown Output Format

**File**: `src/output/markdown_formatter.py` (new)

- `format_markdown_summary(summary: ExecutionSummary) -> str`
- Format execution summary as Markdown
- Include:
  - Executive summary table
  - Preflight check results
  - Per-repository details
  - Statistics and metrics
  - Error summaries
- Human-readable format
- Suitable for documentation or reports

**File**: `src/output/markdown_templates.py` (new)

- Markdown templates for different sections:
  - Summary table
  - Repository details
  - Error details
  - Statistics

### 8. CLI Output Integration

**File**: `src/cli/main.py` (expand)

Add options:
- `--output-format`: Choose output format (json, markdown)
- `--output-file`: Write output to file (default: stdout)
- `--quiet`: Suppress progress messages
- `--verbose`: Detailed progress messages

**File**: `src/cli/output.py` (new)

- `write_output(summary: ExecutionSummary, format: str, file: Path | None) -> None`
- Handle stdout vs file output
- Format based on user choice
- Handle errors gracefully

### 9. Progress Messages

**File**: `src/utils/progress_messages.py` (new)

- `format_progress_message(update: ProgressUpdate) -> str`
- Human-readable progress messages
- Include repository name and status
- Show percentage complete
- Use colors/formatting (optional)

**File**: `src/cli/main.py` (expand)

- Output progress messages to stderr
- Respect `--quiet` flag
- Format messages consistently

### 10. Statistics Calculation

**File**: `src/utils/statistics.py` (new)

- `calculate_statistics(results: list[IntegrationResult]) -> ExecutionStatistics`
- Calculate:
  - Average times for each phase
  - Scanner type distribution
  - Failure type distribution
  - Success rates
  - Remediation statistics
- Handle empty results gracefully

## Acceptance Criteria

- ✅ Processes multiple repositories concurrently
- ✅ Supports configurable number of parallel workers (default: 4)
- ✅ Handles errors without affecting other repositories
- ✅ Provides accurate progress reporting
- ✅ Supports disabling parallel processing
- ✅ Outputs complete JSON summary with all details
- ✅ Outputs human-readable Markdown summary
- ✅ Includes preflight check results in output
- ✅ Includes repository analysis details
- ✅ Includes integration strategies
- ✅ Includes implementation results and PR URLs
- ✅ Includes remediation results
- ✅ Progress messages are clear and informative
- ✅ All tests pass with 80%+ code coverage

## Testing Strategy

### Unit Tests

- Test parallel processing with various worker counts
- Test error handling in parallel execution
- Test result aggregation
- Test progress reporting
- Test JSON formatting
- Test Markdown formatting
- Test statistics calculation

### Integration Tests

- Test full parallel execution workflow
- Test output formatting
- Test progress reporting
- Test error scenarios

### Test Scenarios

- Process 10 repositories in parallel
- Handle errors in some repositories
- Generate JSON output
- Generate Markdown output
- Disable parallel processing
- Test with different worker counts

## Dependencies

- All previous milestones (1-5)
- asyncio for parallel processing
- JSON and Markdown formatting libraries

## Success Metrics

- Parallel processing efficiency: 3x speedup vs sequential
- Processes 100 repositories in < 30 minutes (with parallel processing)
- Output accuracy: 100% complete summaries
- Progress reporting: Real-time updates
- Error isolation: Errors in one repo don't affect others

## Out of Scope

- Distributed processing across machines
- Real-time web dashboard
- Advanced analytics and visualization
- Export to other formats (CSV, Excel, etc.)

## Notes

- Parallel processing uses async/await for efficiency
- Progress messages go to stderr, results to stdout
- Output formats should be complete and accurate
- Statistics help users understand execution patterns
- Error handling is critical for parallel execution
- Worker count should be configurable but have sensible defaults


