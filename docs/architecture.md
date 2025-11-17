# Architecture Document
## SonarQube Pipeline Agent

**Version:** 1.6  
**Date:** December 2024  
**Status:** Active Development  
**Current Milestone:** Milestone 7 - Learning System

---

## Table of Contents

1. [Overview](#overview)
2. [Implementation Status](#implementation-status)
3. [System Architecture](#system-architecture)
4. [Component Design](#component-design)
5. [Agent Architecture](#agent-architecture)
6. [Data Models](#data-models)
7. [Execution Flow](#execution-flow)
8. [Technology Stack](#technology-stack)
9. [Design Patterns](#design-patterns)
10. [State Management](#state-management)
11. [Error Handling](#error-handling)
12. [Security Architecture](#security-architecture)
13. [Scalability Considerations](#scalability-considerations)

---

## Overview

The SonarQube Pipeline Agent is a multi-agent orchestration system built using **pydantic-ai** and **pydantic-graph** for intelligent, autonomous integration of SonarQube code quality analysis into CI/CD pipelines. The system leverages Large Language Models (LLMs) to make intelligent decisions about scanner selection, workflow generation, and failure remediation.

### Key Architectural Principles

1. **Agent-Driven**: All decisions are made by LLM agents, not hardcoded templates
2. **Graph-Based Execution**: Uses pydantic-graph for orchestration and state management
3. **Functional Programming**: Clean, composable functions with type hints
4. **Type Safety**: Pydantic models for all data structures
5. **Async/Await**: Full async support for parallel processing
6. **Modular Design**: Small, focused modules (< 300 lines) and functions (< 20 lines)

---

## Implementation Status

### Current Implementation (Milestone 7 - Learning System)

**Implemented Components:**
- ✅ **CLI Interface**: Click-based CLI with `config`, `preflight`, `discover`, `analyze`, `strategy`, `execute`, `remediate`, `integrate`, `templates`, `insights`, and `statistics` commands
- ✅ **Configuration Management**: `AgentConfig` model with environment variable loading and validation
- ✅ **API Clients**: HTTP clients for GitHub and SonarQube with retry logic and workflow monitoring
- ✅ **Preflight Checks**: Comprehensive validation of connectivity and authentication
- ✅ **Data Models**: Core Pydantic models (`AgentConfig`, `RepositoryContext`, `RepositoryInfo`, `SonarQubeStrategy`, `ExpertResponse`, `WorkflowStructure`, `PreflightResult`, `IntegrationResult`, `ExecutionResult`, `ExecutionPreview`, `FailureType`, `FailureAnalysis`, `WorkflowFix`, `RemediationPlan`, `RemediationResult`, `PipelineStatus`, `ProgressUpdate`, `ExecutionStatistics`, `ExecutionSummary`, `WorkflowTemplate`, `IntegrationInsight`, `Pattern`, `SuccessStatistics`)
- ✅ **Repository Discovery**: GitHub organization/user repository discovery with SonarQube integration filtering
- ✅ **Scanner Agent**: Full repository analysis agent with comprehensive analysis capabilities
- ✅ **Scanner Graph**: pydantic-graph based workflow for repository analysis
- ✅ **Strategist Agent**: LLM-based strategy generation with scanner selection and project key generation
- ✅ **Expert Agent**: RAG-based knowledge system with documentation search and best practices
- ✅ **Strategy Graph**: pydantic-graph based workflow for strategy creation
- ✅ **Executor Agent**: Workflow generation, branch creation, file management, secret management, and PR creation
- ✅ **Executor Graph**: pydantic-graph based workflow for execution (GenerateWorkflow → ValidateWorkflow → CreateBranch → CreateWorkflowFile → CreateSecret → CreatePullRequest)
- ✅ **Remediation Agent**: Pipeline failure analysis and automatic fix generation
- ✅ **Remediation Graph**: pydantic-graph based workflow for pipeline monitoring and remediation (MonitorPipeline → CheckStatus → DetectFailure → AnalyzeFailure → GenerateFix → ApplyFix)
- ✅ **Analysis Tools**: Complete suite of repository analysis tools
- ✅ **Strategy Tools**: Scanner selection, validation, project key generation, SonarQube project management
- ✅ **Execution Tools**: Workflow generation, YAML validation, branch management, file management, secret management, PR management, dry-run preview
- ✅ **Remediation Tools**: Pipeline monitoring, failure detection, failure analysis, fix generation, fix application, iteration management, wait calculation
- ✅ **Expert Knowledge Tools**: In-memory RAG system with documentation search, best practices, and troubleshooting
- ✅ **Knowledge Base**: Markdown-based knowledge files for best practices and scanner selection
- ✅ **Communication Infrastructure**: Agent message passing and conversation tracking
- ✅ **Parallel Processing**: Multi-repository parallel analysis with configurable workers
- ✅ **Orchestrator Module**: Parallel orchestrator with progress reporting and result aggregation
- ✅ **Output Formatters**: JSON and Markdown output formatters with comprehensive execution summaries
- ✅ **Utility Modules**: Error handling, parallel processing, progress reporting, statistics calculation, semaphore management
- ✅ **Learning System**: Template storage and reuse, insight storage, success tracking, knowledge base updates, template matching and similarity calculation
- ✅ **Learning Orchestrator**: Integration of learning system into workflow execution
- ✅ **Docker Setup**: Containerization with Dockerfile

**Module Structure (Current):**
```
src/
├── models/              # Pydantic models ✅
│   ├── config.py        # AgentConfig ✅
│   ├── repository.py    # RepositoryContext, RepositoryInfo, ExecutorState, RemediationState ✅
│   ├── strategy.py      # SonarQubeStrategy (full), ExpertResponse, WorkflowStructure ✅
│   ├── result.py        # PreflightResult, IntegrationResult, ExecutionResult, ExecutionPreview, FailureType, FailureAnalysis, WorkflowFix, RemediationPlan, RemediationResult, PipelineStatus, ProgressUpdate, ExecutionStatistics, ExecutionSummary ✅
│   └── learning.py      # WorkflowTemplate, IntegrationInsight, Pattern, SuccessStatistics ✅
├── clients/              # API clients ✅
│   ├── base.py          # HTTP client utilities with retry ✅
│   ├── github.py         # GitHub API client (extended: branches, files, secrets, PRs, workflow runs, job logs) ✅
│   └── sonarqube.py     # SonarQube API client (with project management) ✅
├── agents/               # Agent implementations ✅
│   ├── scanner.py       # Scanner Agent ✅
│   ├── strategist.py    # Strategist Agent ✅
│   ├── expert.py        # Expert Agent ✅
│   ├── executor.py      # Executor Agent ✅
│   ├── remediation.py  # Remediation Agent ✅
│   └── communication.py # Agent communication infrastructure ✅
├── graphs/               # Graph definitions ✅
│   ├── scanner_graph.py # Scanner workflow graph ✅
│   ├── strategy_graph.py # Strategy creation graph ✅
│   ├── executor_graph.py # Executor workflow graph ✅
│   └── remediation_graph.py # Remediation workflow graph ✅
├── tools/                # Analysis, strategy, and execution tools ✅
│   ├── repository_discovery.py    # Repository discovery & filtering ✅
│   ├── repository_cloning.py      # Git repository cloning ✅
│   ├── language_detection.py       # Language detection ✅
│   ├── build_system_detection.py  # Build system detection ✅
│   ├── test_framework_detection.py # Test framework detection ✅
│   ├── coverage_detection.py      # Coverage tool detection ✅
│   ├── ci_analysis.py             # CI file analysis ✅
│   ├── project_structure_detection.py # Project structure detection ✅
│   ├── dependency_analysis.py      # Dependency extraction ✅
│   ├── scanner_selection.py        # Scanner selection logic ✅
│   ├── scanner_validation.py        # Scanner validation ✅
│   ├── project_key_generation.py   # Project key generation ✅
│   ├── sonarqube_project.py        # SonarQube project management ✅
│   ├── expert_knowledge.py         # Expert knowledge RAG system ✅
│   ├── workflow_generator.py       # Workflow generation with template reuse ✅
│   ├── workflow_templates.py       # Workflow templates (dotnet, maven, nodejs, cli) ✅
│   ├── template_reuse.py           # Template reuse tools ✅
│   ├── yaml_validation.py          # YAML validation ✅
│   ├── branch_management.py        # Branch creation and management ✅
│   ├── file_management.py          # Workflow file creation ✅
│   ├── secret_management.py        # Secret creation and management ✅
│   ├── pr_management.py            # PR creation and management ✅
│   ├── dry_run.py                  # Dry-run preview ✅
│   ├── pipeline_monitoring.py      # Pipeline status monitoring ✅
│   ├── failure_detection.py        # Failure type detection ✅
│   ├── failure_analysis.py         # Failure log analysis ✅
│   ├── failure_patterns.py        # Failure pattern matching ✅
│   ├── fix_generation.py           # Fix generation from analysis ✅
│   ├── fix_application.py          # Apply fixes to repository ✅
│   ├── fix_applicators.py          # Fix applicator functions ✅
│   ├── iteration_management.py     # Remediation iteration control ✅
│   └── wait_calculation.py         # Wait time calculation for polling ✅
├── orchestrator/         # Orchestration components ✅
│   ├── parallel_orchestrator.py    # Parallel repository processing with progress ✅
│   ├── result_aggregator.py        # Thread-safe result aggregation ✅
│   └── learning_orchestrator.py    # Learning system integration ✅
├── output/               # Output formatting ✅
│   ├── formatters.py     # Output formatter factory ✅
│   ├── json_formatter.py # JSON output formatter ✅
│   ├── markdown_formatter.py # Markdown output formatter ✅
│   └── markdown_templates.py # Markdown template utilities ✅
├── knowledge/            # Knowledge base ✅
│   ├── best_practices.md # Best practices documentation ✅
│   └── scanner_selection.md # Scanner selection guide ✅
├── learning/             # Learning system ✅
│   ├── template_storage.py         # Template storage and retrieval ✅
│   ├── template_capture.py         # Template capture from successful integrations ✅
│   ├── template_matcher.py         # Template matching logic ✅
│   ├── template_reuse.py           # Template reuse and adaptation ✅
│   ├── insight_storage.py           # Insight storage for learnings ✅
│   ├── success_tracking.py         # Success rate tracking ✅
│   ├── knowledge_updater.py         # Knowledge base updater ✅
│   ├── similarity.py                # Template similarity calculation ✅
│   ├── storage.py                   # Storage backend (file-based) ✅
│   └── storage_paths.py            # Storage path management ✅
├── utils/                # Utility functions ✅
│   ├── validation.py     # PreflightChecker ✅
│   ├── error_handling.py  # Parallel error handling ✅
│   ├── parallel.py       # Parallel processing utilities ✅
│   ├── progress.py       # Progress reporting utilities ✅
│   ├── progress_messages.py # Progress message formatting ✅
│   ├── semaphore.py      # Rate-limited semaphore ✅
│   └── statistics.py     # Statistics calculation ✅
└── cli/                  # CLI interface ✅
    ├── main.py          # Click CLI entry point ✅
    ├── commands/         # CLI commands ✅
    │   ├── config.py     # Config command ✅
    │   ├── preflight.py  # Preflight command ✅
    │   ├── discover.py   # Discover command ✅
    │   ├── analyze.py    # Analyze command ✅
    │   ├── strategy.py   # Strategy generation command ✅
    │   ├── execute.py    # Execute command ✅
    │   ├── remediate.py  # Remediate command ✅
    │   ├── integrate.py  # Integrate command (placeholder) ✅
    │   ├── templates.py  # Templates command (list, show, delete) ✅
    │   ├── insights.py   # Insights command (show, patterns) ✅
    │   └── statistics.py # Statistics command ✅
    ├── output.py         # CLI output utilities ✅
    └── utils/            # CLI utilities ✅
        ├── analysis.py   # Analysis helpers ✅
        └── output.py     # Output formatting helpers ✅
```

### Planned Implementation (Future Milestones)

**Not Yet Implemented:**
- ⏳ **Integration Graph**: Full integration workflow graph (combining Scanner → Strategist → Executor → Remediation)
- ⏳ **Advanced RAG System**: Upgrade from in-memory to vector store (FAISS/Chroma)
- ⏳ **Template Versioning**: Version control for templates with rollback capability
- ⏳ **Distributed Learning**: Learning across multiple agent instances

**Future Module Structure (Planned):**
```
src/
└── graphs/              # Additional graph definitions (planned)
    └── integration.py   # Full integration workflow graph
```

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLI Entry Point                         │
│                    (Click-based command-line)                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Orchestrator Agent                         │
│  - Coordinates agent execution                                   │
│  - Manages parallel processing                                   │
│  - Handles preflight checks                                      │
│  - Produces final output                                         │
└──────────────┬──────────────────────────────┬───────────────────┘
               │                              │
               ▼                              ▼
┌──────────────────────────────┐  ┌──────────────────────────────┐
│    Repository Processing     │  │   Preflight Validation      │
│         Pipeline              │  │   - SonarQube connectivity  │
│                               │  │   - Token validation        │
│  ┌────────────────────────┐  │  │   - CI provider access      │
│  │  Scanner Agent         │  │  └──────────────────────────────┘
│  │  (Repository Analysis) │  │
│  └───────────┬────────────┘  │
│              │                │
│              ▼                │
│  ┌────────────────────────┐  │
│  │  Strategist Agent     │  │
│  │  (Integration Plan)    │  │
│  └───────────┬────────────┘  │
│              │                │
│              ▼                │
│  ┌────────────────────────┐  │
│  │  Executor Agent       │  │
│  │  (Implementation)     │  │
│  └───────────┬────────────┘  │
│              │                │
│              ▼                │
│  ┌────────────────────────┐  │
│  │  Remediation Agent    │  │
│  │  (Pipeline Monitoring) │  │
│  └────────────────────────┘  │
└──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Expert Agent                               │
│  - RAG-based knowledge system                                   │
│  - SonarQube documentation access                               │
│  - Best practices guidance                                      │
│  - Troubleshooting assistance                                   │
└─────────────────────────────────────────────────────────────────┘
```

### Component Layers

1. **Presentation Layer**: CLI interface (Click) ✅ *Implemented*
2. **Orchestration Layer**: Graph-based agent coordination ✅ *Implemented* (Scanner Graph, Strategy Graph, Executor Graph)
3. **Agent Layer**: Specialized AI agents ✅ *Implemented* (Scanner Agent, Strategist Agent, Expert Agent, Executor Agent)
4. **Integration Layer**: CI/CD platform APIs, SonarQube APIs ✅ *Implemented*
5. **Analysis Layer**: Repository analysis tools ✅ *Implemented*
6. **Execution Layer**: Workflow generation, file management, PR creation ✅ *Implemented*
7. **Data Layer**: State persistence, knowledge base ⏳ *Partially Implemented* (In-memory knowledge base, state persistence planned)

---

## Component Design

### 1. CLI Interface ✅ *Implemented*

**Purpose**: Command-line interface for interacting with the agent.

**Responsibilities**:
- Display configuration (with masked secrets)
- Run preflight checks
- Discover repositories from GitHub organizations/users
- Analyze repositories (single or multiple)
- Generate SonarQube integration strategies
- Execute integration strategies (create workflows, branches, PRs)
- Full integration workflow (placeholder for future implementation)

**Implementation**:
```14:27:src/cli/main.py
@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """SonarQube Pipeline Agent - Intelligent CI/CD integration."""
    pass


cli.add_command(config)
cli.add_command(preflight)
cli.add_command(integrate)
cli.add_command(discover)
cli.add_command(analyze)
cli.add_command(strategy)
cli.add_command(execute)
```

**Commands**:
- `config`: Display configuration with masked secrets ✅
- `preflight`: Run preflight checks ✅
- `discover`: Discover repositories from GitHub organization/user ✅
- `analyze`: Analyze single repository or all repositories in an organization ✅
- `strategy`: Generate SonarQube integration strategy for a repository ✅
- `execute`: Execute integration strategy (create workflow, branch, PR) ✅
- `remediate`: Remediate SonarQube pipeline failures for a PR ✅
- `integrate`: Integration workflow (placeholder for full integration graph) ✅
- `templates`: Manage workflow templates (list, show, delete) ✅
- `insights`: View integration insights and patterns ✅
- `statistics`: Show success statistics by repository type ✅

### 2. Configuration Management ✅ *Implemented*

**Purpose**: Load and validate configuration from environment variables.

**Implementation**:
```6:66:src/models/config.py
class AgentConfig(BaseModel):
    """Configuration model with environment variable loading."""

    sonar_token: str = Field(..., description="SonarQube/SonarCloud authentication token")
    sonar_url: str | None = Field(
        default=None, description="SonarQube server URL (optional for SonarCloud)"
    )
    sonar_organization: str = Field(..., description="SonarQube organization key")
    github_token: str = Field(..., description="GitHub personal access token")
    github_organization: str | None = Field(
        default=None, description="Default GitHub organization (optional)"
    )
    llm_provider: Literal["openrouter", "openai", "anthropic"] = Field(
        default="openrouter", description="LLM provider"
    )
    llm_api_key: str = Field(..., description="LLM API key")
    llm_model: str = Field(
        default="anthropic/claude-3.5-sonnet",
        description="LLM model identifier",
    )
    max_parallel_workers: int = Field(
        default=4, ge=1, le=10, description="Number of parallel workers"
    )
    enable_parallel: bool = Field(
        default=True, description="Enable/disable parallel processing"
    )
    # ... validation and loading methods ...
```

### 3. API Clients ✅ *Implemented*

**Purpose**: HTTP clients for external API integration.

**Base Client**:
```11:58:src/clients/base.py
def create_http_client(
    base_url: str,
    token: str | None = None,
    timeout: float = 30.0,
) -> httpx.AsyncClient:
    """Create an HTTP client with authentication."""
    # ... implementation ...

async def make_request(
    client: httpx.AsyncClient,
    method: str,
    path: str,
    max_retries: int = 3,
    backoff: float = 1.0,
    **kwargs: Any,
) -> httpx.Response:
    """Make HTTP request with retry logic using tenacity."""
    # ... implementation ...
```

**SonarQube Client**:
```5:51:src/clients/sonarqube.py
async def verify_connectivity(url: str, token: str) -> bool:
    """Verify SonarQube connectivity."""
    # ... implementation ...

async def verify_token(url: str, token: str) -> bool:
    """Verify SonarQube token authentication."""
    # ... implementation ...

async def verify_organization_access(url: str, token: str, org_key: str) -> bool:
    """Verify access to organization."""
    # ... implementation ...

async def project_exists(url: str, token: str, project_key: str) -> bool:
    """Check if SonarQube project exists."""
    # ... implementation ...

async def create_project(url: str, token: str, project_key: str, name: str, organization: str) -> bool:
    """Create SonarQube project."""
    # ... implementation ...

async def bind_project_to_repo(url: str, token: str, project_key: str, repo_url: str) -> bool:
    """Bind SonarQube project to repository URL."""
    # ... implementation ...
```

**GitHub Client**:
```5:587:src/clients/github.py
async def verify_token(token: str) -> bool:
    """Verify GitHub token authentication."""
    # ... implementation ...

async def get_user(token: str) -> dict[str, Any]:
    """Get authenticated user information."""
    # ... implementation ...

async def list_organization_repos(
    token: str,
    org: str,
    per_page: int = 100,
) -> list[dict[str, Any]]:
    """List repositories from a GitHub organization."""
    # ... implementation ...

async def list_user_repos(
    token: str,
    username: str,
    per_page: int = 100,
) -> list[dict[str, Any]]:
    """List repositories from a GitHub user."""
    # ... implementation ...

async def get_repository(token: str, full_name: str) -> dict[str, Any]:
    """Get repository information by full name."""
    # ... implementation ...

async def get_repository_contents(
    token: str,
    full_name: str,
    path: str = "",
) -> list[dict[str, Any]]:
    """Get repository contents at a specific path."""
    # ... implementation ...

async def get_workflow_runs(
    token: str,
    repo: str,
    branch: str | None = None,
    per_page: int = 10,
) -> list[dict[str, Any]]:
    """Get workflow runs for a repository."""
    # ... implementation ...

async def get_workflow_run(
    token: str,
    repo: str,
    run_id: int,
) -> dict[str, Any] | None:
    """Get specific workflow run."""
    # ... implementation ...

async def get_workflow_jobs(
    token: str,
    repo: str,
    run_id: int,
) -> list[dict[str, Any]]:
    """Get jobs for a workflow run."""
    # ... implementation ...

async def get_job_logs(
    token: str,
    repo: str,
    job_id: int,
) -> str | None:
    """Get logs for a specific job."""
    # ... implementation ...

async def wait_for_workflow_completion(
    token: str,
    repo: str,
    run_id: int,
    timeout: int = 600,
    check_interval: int = 10,
) -> str:
    """Wait for workflow completion with timeout."""
    # ... implementation ...

async def update_file(
    token: str,
    repo: str,
    path: str,
    content: str,
    branch: str,
    message: str,
    sha: str,
) -> bool:
    """Update file in repository."""
    # ... implementation ...
```

### 4. Preflight Checks ✅ *Implemented*

**Purpose**: Validate configuration and connectivity before execution.

**Implementation**:
```11:165:src/utils/validation.py
class PreflightChecker:
    """Preflight checks for configuration and connectivity."""

    def __init__(self, config: AgentConfig):
        self.config = config

    async def check_sonarqube_connectivity(self) -> PreflightResult:
        """Check SonarQube connectivity."""
        # ... implementation ...

    async def check_sonarqube_authentication(self) -> PreflightResult:
        """Check SonarQube token authentication."""
        # ... implementation ...

    async def check_organization_access(self) -> PreflightResult:
        """Check organization access."""
        # ... implementation ...

    async def check_github_authentication(self) -> PreflightResult:
        """Check GitHub token authentication."""
        # ... implementation ...

    async def check_llm_connectivity(self) -> PreflightResult:
        """Check LLM provider connectivity."""
        # ... implementation ...

    async def run_all_checks(self) -> list[PreflightResult]:
        """Run all preflight checks."""
        # ... implementation ...
```

### 5. Output Formatters ✅ *Implemented*

**Purpose**: Format execution results and summaries for display and export.

**Components**:

**Formatter Factory** (`formatters.py`):
- Routes formatting requests to appropriate formatter based on output format
- Supports JSON and Markdown formats

**JSON Formatter** (`json_formatter.py`):
- Serializes execution summaries to JSON
- Handles nested Pydantic models and datetime objects
- Provides pretty-printed output with indentation

**Markdown Formatter** (`markdown_formatter.py`):
- Formats execution summaries as human-readable Markdown
- Includes summary tables, preflight results, repository details, statistics, and error summaries
- Uses template utilities for consistent formatting

**Markdown Templates** (`markdown_templates.py`):
- Template functions for formatting different sections:
  - Summary tables
  - Preflight check results
  - Repository details
  - Statistics sections
  - Error summaries

**Implementation**:
```10:20:src/output/formatters.py
def format_output(
    summary: ExecutionSummary, output_format: Literal["json", "markdown"]
) -> str:
    """Format output based on format type."""
    if output_format == "json":
        return format_json_summary(summary)
    elif output_format == "markdown":
        return format_markdown_summary(summary)
    else:
        raise ValueError(f"Unknown output format: {output_format}")
```

### 6. Utility Modules ✅ *Implemented*

**Purpose**: Shared utility functions for error handling, parallel processing, progress reporting, and statistics.

**Components**:

**Error Handling** (`error_handling.py`):
- Handles errors in parallel execution
- Creates error results with proper logging
- Prevents parallel processing failures from crashing the entire operation

**Parallel Processing** (`parallel.py`):
- Generic parallel processing utility with configurable workers
- Respects `enable_parallel` configuration flag
- Supports error handlers for graceful failure handling
- Uses semaphore-based throttling

**Progress Reporting** (`progress.py`):
- Progress update reporting with status tracking
- Supports quiet mode for non-interactive execution
- Integrates with Click for CLI output

**Progress Messages** (`progress_messages.py`):
- Formats progress updates as human-readable messages
- Includes status icons and percentage calculations
- Provides consistent progress message formatting

**Semaphore** (`semaphore.py`):
- Rate-limited semaphore for controlling concurrent API calls
- Prevents API rate limit violations
- Supports async context manager pattern

**Statistics** (`statistics.py`):
- Calculates execution statistics from results
- Tracks scanner distribution, failure types, and remediation iterations
- Aggregates statistics across multiple repository processing runs

**Implementation**:
```12:44:src/utils/parallel.py
async def process_items_parallel(
    items: list[T],
    processor: Callable[[T], Awaitable[R]],
    config: AgentConfig,
    error_handler: Optional[Callable[[T, Exception], R]] = None,
) -> list[R]:
    """Process items in parallel with configurable workers."""
    if not config.enable_parallel or len(items) == 1:
        results: list[R] = []
        for item in items:
            try:
                result = await processor(item)
                results.append(result)
            except Exception as e:
                if error_handler:
                    results.append(error_handler(item, e))
                else:
                    raise
        return results

    semaphore = asyncio.Semaphore(config.max_parallel_workers)

    async def process_with_semaphore(item: T) -> R:
        async with semaphore:
            try:
                return await processor(item)
            except Exception as e:
                if error_handler:
                    return error_handler(item, e)
                raise

    tasks = [process_with_semaphore(item) for item in items]
    return list(await asyncio.gather(*tasks, return_exceptions=False))
```

### 7. Repository Discovery Tools ✅ *Implemented*

**Purpose**: Discover repositories from GitHub and filter existing SonarQube integrations.

**Implementation**:
```15:128:src/tools/repository_discovery.py
async def discover_repositories(
    config: AgentConfig,
    organization: str | None = None,
    username: str | None = None,
) -> list[RepositoryInfo]:
    """Discover repositories from GitHub organization or user."""
    # ... implementation ...

async def detect_sonarqube_integration(
    config: AgentConfig,
    repo_info: RepositoryInfo,
) -> bool:
    """Detect if repository has existing SonarQube integration."""
    # ... implementation ...

async def filter_existing_integrations(
    config: AgentConfig,
    repos: list[RepositoryInfo],
) -> list[RepositoryInfo]:
    """Filter out repositories with existing SonarQube integration."""
    # ... implementation ...
```

### 8. Analysis Tools ✅ *Implemented*

**Purpose**: Comprehensive repository analysis tools for detecting languages, build systems, test frameworks, and more.

**Available Tools**:
- `repository_cloning.py`: Clone repositories with shallow clone support ✅
- `language_detection.py`: Detect programming languages ✅
- `build_system_detection.py`: Identify build systems (Maven, Gradle, npm, etc.) ✅
- `test_framework_detection.py`: Detect test frameworks ✅
- `coverage_detection.py`: Detect coverage tools ✅
- `ci_analysis.py`: Analyze CI/CD configuration files ✅
- `project_structure_detection.py`: Detect project structure (monorepo, multi-module, single-module) ✅
- `dependency_analysis.py`: Extract key dependencies and versions ✅

### 8a. Strategy Tools ✅ *Implemented*

**Purpose**: Tools for strategy generation and SonarQube project management.

**Available Tools**:
- `scanner_selection.py`: Select appropriate scanner based on repository context ✅
- `scanner_validation.py`: Validate scanner choice against languages/build systems ✅
- `project_key_generation.py`: Generate SonarQube project keys ✅
- `sonarqube_project.py`: Create and manage SonarQube projects ✅
- `expert_knowledge.py`: RAG system for expert guidance (documentation search, best practices, troubleshooting) ✅

### 8b. Execution Tools ✅ *Implemented*

**Purpose**: Tools for executing integration strategies (workflow generation, file management, PR creation).

**Available Tools**:
- `workflow_generator.py`: Generate GitHub Actions workflow YAML based on strategy ✅
- `workflow_templates.py`: Workflow templates for dotnet, maven, nodejs, and CLI scanners ✅
- `yaml_validation.py`: Validate workflow YAML syntax and structure ✅
- `branch_management.py`: Generate branch names and create branches ✅
- `file_management.py`: Create workflow files in repositories ✅
- `secret_management.py`: Create and manage GitHub secrets ✅
- `pr_management.py`: Generate PR titles/descriptions and create/update pull requests ✅
- `dry_run.py`: Preview execution without creating files or PRs ✅

**Tool Integration**:
```1:41:src/tools/__init__.py
"""Repository analysis tools."""

from .repository_discovery import discover_repositories, filter_existing_integrations
from .repository_cloning import clone_repository, cleanup_repository
from .language_detection import detect_languages
from .build_system_detection import detect_build_systems
from .test_framework_detection import detect_test_frameworks
from .coverage_detection import detect_coverage_tools
from .ci_analysis import analyze_ci_files
from .project_structure_detection import detect_project_structure
from .dependency_analysis import extract_dependencies
from .scanner_selection import select_scanner
from .scanner_validation import validate_scanner_choice
from .project_key_generation import generate_project_key
from .expert_knowledge import (
    search_documentation,
    get_best_practices,
    troubleshoot_error,
)
from .sonarqube_project import ensure_project_exists
```

### 7. Orchestrator Module ✅ *Implemented*

**Purpose**: Coordinates parallel repository processing with progress reporting and result aggregation.

**Components**:

**Parallel Orchestrator** (`parallel_orchestrator.py`):
- Processes multiple repositories in parallel with configurable workers
- Provides progress reporting with status updates
- Handles errors gracefully with error result creation
- Supports quiet mode for non-interactive execution

**Implementation**:
```36:92:src/orchestrator/parallel_orchestrator.py
async def process_repositories_parallel(
    repositories: list[str],
    processor: Callable[[str], Awaitable[IntegrationResult]],
    config: AgentConfig,
    quiet: bool = False,
) -> list[IntegrationResult]:
    """Process multiple repositories in parallel with progress reporting."""
    total = len(repositories)
    report_progress_start(total, quiet=quiet)

    get_count, increment = _create_counter()

    async def process_with_progress(repo: str) -> IntegrationResult:
        """Process repository with progress reporting."""
        try:
            report_progress_update(
                current=get_count(),
                total=total,
                repository=repo,
                status="analyzing",
                message="Starting analysis",
                quiet=quiet,
            )
            result = await processor(repo)
            increment()
            report_progress_update(
                current=get_count(),
                total=total,
                repository=repo,
                status="complete" if result.success else "error",
                message="Completed" if result.success else f"Failed: {', '.join(result.errors)}",
                quiet=quiet,
            )
            return result
        except Exception as e:
            error_result = handle_parallel_error(repo, e)
            increment()
            report_progress_update(
                current=get_count(),
                total=total,
                repository=repo,
                status="error",
                message=f"Error: {str(e)}",
                quiet=quiet,
            )
            return error_result

    results = await process_items_parallel(
        repositories,
        process_with_progress,
        config,
        error_handler=handle_parallel_error,
    )

    report_progress_complete(len(results), total, quiet=quiet)
    return results
```

**Result Aggregator** (`result_aggregator.py`):
- Thread-safe result collection for parallel processing
- Creates execution summaries with statistics
- Tracks timing and success/failure counts

**Implementation**:
```10:51:src/orchestrator/result_aggregator.py
def create_result_aggregator() -> tuple[Callable[[IntegrationResult], None], Callable[[], list[IntegrationResult]]]:
    """Create thread-safe result aggregator functions."""
    results: list[IntegrationResult] = []
    lock = threading.Lock()

    def add_result(result: IntegrationResult) -> None:
        """Add result to aggregator."""
        with lock:
            results.append(result)

    def get_results() -> list[IntegrationResult]:
        """Get all results."""
        with lock:
            return results.copy()

    return add_result, get_results


def create_summary_from_results(
    results: list[IntegrationResult],
    start_time: datetime,
    end_time: Optional[datetime] = None,
) -> ExecutionSummary:
    """Create execution summary from results."""
    successful = sum(1 for r in results if r.success)
    failed = sum(1 for r in results if not r.success)
    duration = (
        (end_time - start_time).total_seconds() if end_time and start_time else 0.0
    )

    return ExecutionSummary(
        total_repositories=len(results),
        successful=successful,
        failed=failed,
        skipped=0,
        results=results.copy(),
        start_time=start_time,
        end_time=end_time,
        duration_seconds=duration,
        statistics=ExecutionStatistics(),
    )
```

### 9. Scanner Agent (Agent 1) ✅ *Implemented*

**Purpose**: Deep analysis of repository structure, languages, and build systems.

**Responsibilities**:
- Clone repositories (shallow clones)
- Detect programming languages
- Identify build systems (Maven, Gradle, npm, dotnet, etc.)
- Detect test frameworks and coverage tools
- Analyze CI/CD configurations
- Identify project structure (monorepo, multi-module, single module)
- Extract dependencies
- Create `RepositoryContext` object

**Implementation**:
```19:60:src/agents/scanner.py
async def analyze_repository(
    repo_info: RepositoryInfo,
    clone_path: Path,
    temp_dir: Path,
    config: AgentConfig | None = None,
) -> RepositoryContext:
    """Analyze repository and create comprehensive RepositoryContext."""
    cloned_path = await clone_repository(
        repo_info.url,
        clone_path,
        shallow=True,
        branch=repo_info.default_branch,
        github_token=config.github_token if config else None,
    )

    try:
        languages = detect_languages(cloned_path)
        build_systems = detect_build_systems(cloned_path, languages)
        test_frameworks = detect_test_frameworks(cloned_path, languages)
        coverage_tools = detect_coverage_tools(cloned_path, languages)
        ci_files = analyze_ci_files(cloned_path)
        project_structure = detect_project_structure(cloned_path)
        dependencies = extract_dependencies(cloned_path, build_systems)

        return RepositoryContext(
            name=repo_info.name,
            full_name=repo_info.full_name,
            languages=languages,
            build_systems=build_systems,
            test_frameworks=test_frameworks,
            coverage_tools=coverage_tools,
            project_structure=project_structure,
            ci_provider=repo_info.ci_provider,
            existing_ci_files=ci_files,
            dependencies=dependencies,
        )
    finally:
        from ..tools.repository_cloning import cleanup_repository

        if cloned_path.exists():
            cleanup_repository(cloned_path)
```

**State Management**:
```15:25:src/graphs/scanner_graph.py
@dataclass
class ScannerState:
    """State for scanner workflow."""

    repository_info: RepositoryInfo | None = None
    cloned_path: Path | None = None
    repository_context: RepositoryContext | None = None
    temp_dir: Path | None = None
    config: AgentConfig | None = None
    errors: list[str] = field(default_factory=list)
```

**Graph Implementation**:
```27:70:src/graphs/scanner_graph.py
@dataclass
class CloneRepository(BaseNode[ScannerState]):
    """Clone repository node."""

    async def run(self, ctx: GraphRunContext[ScannerState]) -> AnalyzeRepository | End[RepositoryContext]:
        if not ctx.state.repository_info or not ctx.state.temp_dir:
            ctx.state.errors.append("Missing repository_info or temp_dir")
            return End(None)

        try:
            clone_path = ctx.state.temp_dir / ctx.state.repository_info.name
            ctx.state.cloned_path = clone_path
            return AnalyzeRepository()
        except Exception as e:
            ctx.state.errors.append(f"Failed to prepare clone: {e}")
            return End(None)


@dataclass
class AnalyzeRepository(BaseNode[ScannerState]):
    """Analyze repository node."""

    async def run(self, ctx: GraphRunContext[ScannerState]) -> End[RepositoryContext]:
        if not ctx.state.repository_info or not ctx.state.cloned_path or not ctx.state.temp_dir:
            ctx.state.errors.append("Missing required state for analysis")
            return End(None)

        try:
            context = await analyze_repository(
                ctx.state.repository_info,
                ctx.state.cloned_path,
                ctx.state.temp_dir,
                config=ctx.state.config,
            )
            ctx.state.repository_context = context
            return End(context)
        except Exception as e:
            ctx.state.errors.append(f"Analysis failed: {e}")
            return End(None)
```

### 10. Strategist Agent (Agent 2) ✅ *Implemented*

**Purpose**: Create optimal SonarQube integration strategy based on repository analysis.

**Responsibilities**:
- Select appropriate SonarQube scanner
- Determine project key format
- Plan workflow structure
- Identify required configuration parameters
- Assess integration risks
- Consult Expert Agent when needed
- Generate confidence score
- Create `SonarQubeStrategy` object

**Implementation**:
```44:65:src/agents/strategist.py
async def create_strategy(
    context: RepositoryContext,
    config: AgentConfig,
    force_expert_consultation: bool = False,
) -> SonarQubeStrategy:
    """Create SonarQube integration strategy."""
    agent = create_strategist_agent(config)
    
    prompt = _format_strategy_prompt(context, force_expert_consultation)
    result = await agent.run(prompt, deps=config)
    
    strategy = result.output
    
    if force_expert_consultation or strategy.confidence_score < 0.7:
        expert_response = await consult_expert(
            f"Review this strategy for {context.full_name}: {strategy.scanner_type}. Provide recommendations.",
            config,
            context,
        )
        strategy.expert_consultations.append(expert_response)
    
    return strategy
```

**Agent Configuration**:
```14:41:src/agents/strategist.py
def create_strategist_agent(config: AgentConfig) -> Agent[str, SonarQubeStrategy]:
    """Create Strategist Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are a SonarQube integration strategist. Your role is to:
1. Select the appropriate scanner based on repository analysis
2. Generate valid project keys
3. Plan workflow structure (jobs, steps, runners)
4. Identify required configuration parameters
5. Assess integration risks
6. Consult Expert Agent when confidence is low or guidance is needed
7. Generate confidence scores (0.0 to 1.0)

Scanner Selection Rules (STRICT):
- Use 'dotnet-sonarscanner' ONLY for .NET/C# projects
- Use 'maven-sonarscanner' for Java Maven projects
- Use 'sonarqube-scan-action' for JavaScript/TypeScript/Node.js
- Use 'sonar-scanner-cli' for other languages
- NEVER assume scanner type based on repository name alone

Always validate your scanner choice and consult Expert Agent when uncertain."""

    return Agent(
        model_str,
        output_type=SonarQubeStrategy,
        deps_type=AgentConfig,
        system_prompt=system_prompt,
        tools=[consult_expert_tool, select_scanner_tool, generate_project_key_tool, validate_scanner_tool],
    )
```

**Tools Available**:
- `consult_expert_tool`: Consult Expert Agent for guidance
- `select_scanner_tool`: Select scanner based on languages/build systems
- `generate_project_key_tool`: Generate project key
- `validate_scanner_tool`: Validate scanner choice

**Graph Implementation**:
```158:171:src/graphs/strategy_graph.py
def create_strategy_graph() -> Graph[StrategistState]:
    """Create strategy graph for integration strategy creation."""
    return Graph(
        nodes=(
            AnalyzeContext,
            SelectScanner,
            GenerateProjectKey,
            CreateStrategy,
            ConsultExpert,
            EnsureProject,
        ),
        state_type=StrategistState,
    )
```

### 11. Executor Agent (Agent 3) ✅ *Implemented*

**Purpose**: Execute integration strategy by creating files, managing secrets, and opening PRs.

**Responsibilities**:
- Generate CI/CD workflow files (YAML)
- Create appropriately named branches
- Generate professional PR titles and descriptions
- Create or update workflow files
- Create SONAR_TOKEN secret
- Open pull request
- Handle existing PRs
- Support dry-run mode for preview

**Implementation**:
```55:151:src/agents/executor.py
async def execute_strategy(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
    config: AgentConfig,
    dry_run: bool = False,
    branch_name: str | None = None,
    update_existing: bool = False,
) -> ExecutionResult:
    """Execute integration strategy."""
    if dry_run:
        from ..tools.dry_run import preview_execution

        preview = preview_execution(strategy, context)
        return ExecutionResult(
            success=True,
            branch_name=preview.branch_name,
            workflow_path=".github/workflows/sonarcloud.yml",
            errors=[],
        )

    errors: list[str] = []
    pr_url: str | None = None
    final_branch_name: str | None = None

    try:
        workflow_content = generate_workflow(strategy, context)

        is_valid, validation_error = validate_workflow_yaml(workflow_content)
        if not is_valid:
            errors.append(f"Invalid workflow YAML: {validation_error}")
            return ExecutionResult(success=False, errors=errors)

        final_branch_name = branch_name or generate_branch_name(context.name)

        branch_created = await ensure_branch_exists(
            config.github_token,
            context.full_name,
            final_branch_name,
        )
        if not branch_created:
            errors.append("Failed to create branch")
            return ExecutionResult(success=False, errors=errors, branch_name=final_branch_name)

        file_created = await create_workflow_file(
            config.github_token,
            context.full_name,
            workflow_content,
            final_branch_name,
        )
        if not file_created:
            errors.append("Failed to create workflow file")
            return ExecutionResult(
                success=False,
                errors=errors,
                branch_name=final_branch_name,
                workflow_path=".github/workflows/sonarcloud.yml",
            )

        secret_created = await ensure_secret_exists(
            config.github_token,
            context.full_name,
            "SONAR_TOKEN",
            config.sonar_token,
        )
        if not secret_created:
            errors.append("Failed to create SONAR_TOKEN secret")

        pr_title = generate_pr_title(context, strategy)
        pr_description = generate_pr_description(context, strategy)

        pr_url = await create_or_update_pr(
            config.github_token,
            context.full_name,
            final_branch_name,
            pr_title,
            pr_description,
            update_existing,
        )
        if not pr_url:
            errors.append("Failed to create pull request")

        return ExecutionResult(
            success=len(errors) == 0,
            pr_url=pr_url,
            branch_name=final_branch_name,
            workflow_path=".github/workflows/sonarcloud.yml",
            errors=errors,
        )
    except Exception as e:
        errors.append(f"Execution failed: {e}")
        return ExecutionResult(
            success=False,
            errors=errors,
            branch_name=final_branch_name,
            workflow_path=".github/workflows/sonarcloud.yml",
        )
```

**Agent Configuration**:
```17:52:src/agents/executor.py
def create_executor_agent(config: AgentConfig) -> Agent[str, ExecutionResult]:
    """Create Executor Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are an Executor Agent responsible for implementing SonarQube integrations.

Your role is to:
1. Generate valid GitHub Actions workflow YAML files
2. Create branches with appropriate names
3. Create workflow files in the correct location (.github/workflows/sonarcloud.yml)
4. Ensure secrets are created (SONAR_TOKEN)
5. Create or update pull requests with professional titles and descriptions
6. Handle errors gracefully and provide clear error messages

Workflow Requirements:
- Use ubuntu-latest runner
- Use forward slashes (/) for all paths
- Create exactly ONE workflow file: .github/workflows/sonarcloud.yml
- Include proper caching, quality gates, and coverage reporting
- Validate YAML before creating files

Always validate workflow YAML before execution."""

    return Agent(
        model_str,
        output_type=ExecutionResult,
        deps_type=AgentConfig,
        system_prompt=system_prompt,
        tools=[
            generate_workflow_tool,
            validate_workflow_tool,
            create_branch_tool,
            create_workflow_file_tool,
            create_secret_tool,
            create_pr_tool,
        ],
    )
```

**Graph Implementation**:
```228:241:src/graphs/executor_graph.py
def create_executor_graph() -> Graph[ExecutorState]:
    """Create executor graph for workflow generation and PR creation."""
    return Graph(
        nodes=(
            GenerateWorkflow,
            ValidateWorkflow,
            CreateBranch,
            CreateWorkflowFile,
            CreateSecret,
            CreatePullRequest,
        ),
        state_type=ExecutorState,
    )
```

**State Management**:
```44:57:src/models/repository.py
@dataclass
class ExecutorState:
    """State for executor workflow."""

    strategy: "SonarQubeStrategy | None" = None
    repository_context: "RepositoryContext | None" = None
    workflow_content: str | None = None
    branch_name: str | None = None
    pr_url: str | None = None
    dry_run: bool = False
    update_existing: bool = False
    config: "AgentConfig | None" = None
    errors: list[str] = field(default_factory=list)
```

### 12. Remediation Agent (Agent 4) ✅ *Implemented*

**Purpose**: Monitor pipeline executions and automatically fix SonarQube-related failures.

**Responsibilities**:
- Monitor PR pipeline executions
- Detect SonarQube-related failures
- Retrieve job logs
- Analyze failures using LLM
- Categorize failure types (secret_missing, config_error, scanner_error, auth_error, network_error)
- Generate fix recommendations
- Apply fixes to workflow files
- Support up to 5 refinement iterations (configurable)

**Implementation**:
```18:58:src/agents/remediation.py
def create_remediation_agent(config: AgentConfig) -> Agent[str, RemediationPlan]:
    """Create Remediation Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are a Remediation Agent responsible for analyzing SonarQube pipeline failures and generating fixes.

Your role is to:
1. Analyze failure logs to identify root causes
2. Categorize failure types (secret_missing, config_error, scanner_error, auth_error, network_error)
3. Generate targeted fixes for workflow files
4. Consult Expert Agent for complex failures
5. Provide confidence scores (0.0 to 1.0) for fixes
6. Explain remediation plans clearly

Failure Analysis:
- Extract relevant error messages from logs
- Identify root causes
- Suggest specific fixes
- Consider repository context and strategy

Fix Generation:
- Generate minimal, targeted fixes
- Validate fixes before suggesting
- Use appropriate fix applicators
- Ensure fixes are compatible with workflow structure

Always consult Expert Agent for complex or uncertain failures."""

    return Agent(
        model_str,
        output_type=RemediationPlan,
        deps_type=AgentConfig,
        system_prompt=system_prompt,
        tools=[
            analyze_failure_tool,
            generate_fix_tool,
            consult_expert_tool,
            apply_secret_fix_tool,
            apply_config_fix_tool,
            apply_scanner_fix_tool,
        ],
    )
```

**Tools Available**:
- `analyze_failure_tool`: Analyze failure logs and detect failure type
- `generate_fix_tool`: Generate fix based on failure type
- `consult_expert_tool`: Consult Expert Agent for complex failures
- `apply_secret_fix_tool`: Apply secret-related fixes
- `apply_config_fix_tool`: Apply configuration fixes
- `apply_scanner_fix_tool`: Apply scanner-related fixes

**State Management**:
```59:76:src/models/repository.py
@dataclass
class RemediationState:
    """State for remediation workflow."""

    pr_url: str | None = None
    workflow_path: str = ".github/workflows/sonarcloud.yml"
    iteration_count: int = 0
    max_iterations: int = 5
    failure_history: list["FailureAnalysis"] = field(default_factory=list)
    current_fix: "WorkflowFix | None" = None
    applied_fixes: list["WorkflowFix"] = field(default_factory=list)
    repository_context: "RepositoryContext | None" = None
    strategy: "SonarQubeStrategy | None" = None
    config: "AgentConfig | None" = None
    errors: list[str] = field(default_factory=list)
    run_id: int | None = None
    branch_name: str | None = None
```

**Graph Implementation**:
```360:372:src/graphs/remediation_graph.py
def create_remediation_graph() -> Graph[RemediationState]:
    """Create remediation graph for pipeline failure remediation."""
    return Graph(
        nodes=(
            MonitorPipeline,
            CheckStatus,
            DetectFailure,
            AnalyzeFailure,
            GenerateFix,
            ApplyFix,
        ),
        state_type=RemediationState,
    )
```

**Remediation Tools**:
- `pipeline_monitoring.py`: Monitor pipeline status and retrieve workflow runs/jobs ✅
- `failure_detection.py`: Detect failure types from logs using pattern matching ✅
- `failure_analysis.py`: Analyze failure logs using Remediation Agent ✅
- `failure_patterns.py`: Failure pattern matching utilities ✅
- `fix_generation.py`: Generate fixes from failure analysis ✅
- `fix_application.py`: Apply fixes to repository workflow files ✅
- `fix_applicators.py`: Fix applicator functions (secret, config, scanner, path fixes) ✅
- `iteration_management.py`: Control remediation iteration flow ✅
- `wait_calculation.py`: Calculate wait times for pipeline polling ✅

### 13. Expert Agent ✅ *Implemented*

**Purpose**: Provide expert guidance on SonarQube best practices, troubleshooting, and configuration.

**Responsibilities**:
- Answer questions about SonarQube features
- Provide scanner recommendations
- Explain configuration options
- Suggest best practices
- Troubleshoot errors
- Validate configurations
- Access SonarQube documentation via RAG
- Provide source citations

**Implementation**:
```16:45:src/agents/expert.py
def create_expert_agent(config: AgentConfig) -> Agent[str, ExpertResponse]:
    """Create Expert Agent instance."""
    model_str = _format_model_string(config)
    system_prompt = """You are a SonarQube expert with deep knowledge of:
- Scanner selection and configuration
- Best practices for different languages and build systems
- Troubleshooting common errors
- Project setup and organization

Provide accurate, helpful answers with confidence scores and source citations.
Always validate scanner choices against repository context."""

    return Agent(
        model_str,
        output_type=ExpertResponse,
        system_prompt=system_prompt,
        tools=[search_documentation, validate_scanner_choice, get_best_practices, troubleshoot_error],
    )


async def consult_expert(
    question: str,
    config: AgentConfig,
    context: RepositoryContext | None = None,
) -> ExpertResponse:
    """Consult Expert Agent with a question."""
    agent = create_expert_agent(config)
    deps = context.full_name if context else None
    result = await agent.run(question, deps=deps)
    return result.output
```

**RAG System**:
The Expert Agent uses an in-memory RAG system with knowledge base covering:
- Scanner documentation (dotnet-sonarscanner, maven-sonarscanner, sonarqube-scan-action, sonar-scanner-cli)
- Project key guidelines
- Quality gate configuration
- Coverage reporting
- Best practices by language/build system combination
- Troubleshooting common errors

**Knowledge Base Files**:
- `src/knowledge/best_practices.md`: Best practices documentation
- `src/knowledge/scanner_selection.md`: Scanner selection guide

**Tools Available**:
- `search_documentation`: Search in-memory knowledge base
- `validate_scanner_choice`: Validate scanner against repository context
- `get_best_practices`: Get best practices for language/build system
- `troubleshoot_error`: Provide troubleshooting guidance

### 14. Learning System ✅ *Implemented*

**Purpose**: Capture successful workflow templates, store insights from integrations, and reuse templates for similar repositories to improve first-time success rates.

**Responsibilities**:
- Capture successful workflow templates from executed integrations
- Store insights and patterns from integration attempts
- Match templates to similar repository contexts using similarity scoring
- Reuse and adapt templates for new integrations
- Track success rates by repository type and scanner type
- Update knowledge base with learned patterns

**Components**:

**Template Storage** (`template_storage.py`):
- Store and retrieve workflow templates
- Find similar templates based on repository context
- Track template success/failure counts
- File-based storage backend (JSON format)

**Template Capture** (`template_capture.py`):
- Capture templates from successful integrations
- Extract repository characteristics (languages, build systems, project structure)
- Store scanner type and configuration
- Initialize success metrics

**Template Matching** (`template_matcher.py`):
- Find matching templates for repository contexts
- Use similarity scoring with minimum thresholds
- Filter by scanner type and success rate
- Return best match based on similarity and success rate

**Template Reuse** (`template_reuse.py`):
- Adapt templates to current repository context
- Replace project keys and organization keys
- Maintain template structure while customizing content

**Similarity Calculation** (`similarity.py`):
- Calculate similarity between repository contexts
- Weighted scoring based on:
  - Languages overlap (30%)
  - Build systems match (30%)
  - Project structure similarity (20%)
  - Dependencies similarity (20%)
- Returns similarity score (0.0 to 1.0)

**Insight Storage** (`insight_storage.py`):
- Store insights from integration attempts
- Extract common patterns from insights
- Track success/failure patterns
- Calculate pattern success rates

**Success Tracking** (`success_tracking.py`):
- Track success rates by repository type and scanner type
- Record successful and failed integrations
- Calculate average remediation iterations
- Provide statistics for analysis

**Knowledge Updater** (`knowledge_updater.py`):
- Update knowledge base from integration results
- Capture successful templates automatically
- Record insights and patterns
- Update success statistics

**Storage Backend** (`storage.py`):
- Abstract storage interface
- File-based storage implementation
- JSON serialization with datetime handling
- Template, insight, and statistics storage

**Learning Orchestrator** (`learning_orchestrator.py`):
- Integrates learning system into workflow execution
- Captures successful integrations as templates
- Suggests templates for repository contexts
- Updates knowledge base from results

**Implementation**:
```14:61:src/orchestrator/learning_orchestrator.py
class LearningOrchestrator:
    """Integrates learning into workflow."""

    def __init__(
        self,
        template_storage: TemplateStorage | None = None,
        knowledge_updater: KnowledgeUpdater | None = None,
    ):
        """Initialize learning orchestrator."""
        self.template_storage = template_storage or TemplateStorage()
        self.knowledge_updater = knowledge_updater or KnowledgeUpdater()

    def capture_successful_integration(
        self,
        result: ExecutionResult,
        context: RepositoryContext,
        strategy: SonarQubeStrategy,
        workflow_content: str,
    ) -> None:
        """Capture successful integration as template."""
        if not result.success or not workflow_content:
            return

        template = capture_successful_template(result, context, strategy, workflow_content)
        self.template_storage.save_template(template)

    def suggest_template(
        self, context: RepositoryContext, scanner_type: str
    ) -> WorkflowTemplate | None:
        """Suggest template for repository context."""
        from ..learning import find_matching_template

        return find_matching_template(context, scanner_type, self.template_storage)

    def update_knowledge_base(
        self,
        result: ExecutionResult | IntegrationResult,
        context: RepositoryContext,
        strategy: SonarQubeStrategy | None = None,
        workflow_content: str | None = None,
        iterations: int = 0,
    ) -> None:
        """Update knowledge base from integration result."""
        self.knowledge_updater.update_from_result(
            result, context, strategy, workflow_content, iterations
        )
```

**Template Reuse Integration**:
The workflow generator (`workflow_generator.py`) integrates template reuse:
```17:46:src/tools/workflow_generator.py
def generate_workflow(
    strategy: SonarQubeStrategy,
    context: RepositoryContext,
    use_templates: bool = True,
    template_storage: Optional[TemplateStorage] = None,
) -> str:
    """Generate GitHub Actions workflow YAML for SonarQube integration."""
    if use_templates:
        template_content = get_template_for_context(
            context, strategy, template_storage, use_templates=True
        )
        if template_content:
            return template_content

    scanner_type = strategy.scanner_type

    if scanner_type == "dotnet-sonarscanner":
        return generate_dotnet_workflow(strategy, context)

    if scanner_type == "maven-sonarscanner":
        return generate_maven_workflow(strategy, context)

    if scanner_type == "sonarqube-scan-action":
        return generate_nodejs_workflow(strategy, context)

    if scanner_type == "sonar-scanner-cli":
        return generate_cli_workflow(strategy, context)

    raise ValueError(f"Unknown scanner type: {scanner_type}")
```

**CLI Commands**:
- `templates list`: List stored templates with success rates
- `templates show <id>`: Show template details and workflow content
- `templates delete <id>`: Delete a template
- `insights show`: Show integration insights with findings and recommendations
- `insights patterns`: Show common patterns extracted from insights
- `statistics`: Show success statistics by repository type and scanner type

**Storage Paths** (`storage_paths.py`):
- Templates stored in `~/.sonar-pipeline-agent/templates/`
- Insights stored in `~/.sonar-pipeline-agent/insights/`
- Statistics stored in `~/.sonar-pipeline-agent/statistics.json`

---

## Data Models

All data models are defined using Pydantic and placed in `src/models/`.

### Core Models

#### RepositoryInfo ✅ *Implemented*

**Implementation**:
```5:16:src/models/repository.py
class RepositoryInfo(BaseModel):
    """Information about a discovered repository."""

    name: str = Field(..., description="Repository name")
    full_name: str = Field(..., description="Full repository name (owner/repo)")
    url: str = Field(..., description="Repository URL")
    default_branch: str = Field(..., description="Default branch name")
    has_sonarqube: bool = Field(default=False, description="Whether repository has SonarQube integration")
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"] = Field(
        default="github", description="CI/CD provider"
    )
```

#### RepositoryContext ✅ *Implemented (Full)*

**Current Implementation**:
```18:38:src/models/repository.py
class RepositoryContext(BaseModel):
    """Comprehensive repository analysis context."""

    name: str = Field(..., description="Repository name")
    full_name: str = Field(..., description="Full repository name (owner/repo)")
    languages: list[str] = Field(default_factory=list, description="Programming languages detected")
    build_systems: list[str] = Field(default_factory=list, description="Build systems detected")
    test_frameworks: list[str] = Field(default_factory=list, description="Test frameworks detected")
    coverage_tools: list[str] = Field(default_factory=list, description="Code coverage tools detected")
    project_structure: Literal["monorepo", "multi-module", "single-module"] = Field(
        default="single-module", description="Project structure type"
    )
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"] = Field(
        ..., description="CI/CD provider"
    )
    existing_ci_files: list[str] = Field(default_factory=list, description="Existing CI/CD configuration files")
    dependencies: dict[str, str] = Field(default_factory=dict, description="Key dependencies and versions")
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional repository metadata"
    )
```

#### SonarQubeStrategy ✅ *Implemented (Full)*

**Current Implementation**:
```51:77:src/models/strategy.py
class SonarQubeStrategy(BaseModel):
    """Complete SonarQube integration strategy."""

    scanner_type: Literal[
        "dotnet-sonarscanner",
        "maven-sonarscanner",
        "sonarqube-scan-action",
        "sonar-scanner-cli",
    ] = Field(..., description="SonarQube scanner type")
    project_key: str = Field(..., description="SonarQube project key")
    organization_key: str = Field(..., description="SonarQube organization key")
    workflow_structure: WorkflowStructure = Field(
        default_factory=WorkflowStructure, description="Workflow structure planning"
    )
    configuration: dict[str, Any] = Field(
        default_factory=dict, description="Additional configuration parameters"
    )
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)"
    )
    risks: list[str] = Field(
        default_factory=list, description="Identified risks and challenges"
    )
    expert_consultations: list[ExpertResponse] = Field(
        default_factory=list, description="Expert agent consultations"
    )
```

#### ExpertResponse ✅ *Implemented*

**Implementation**:
```5:16:src/models/strategy.py
class ExpertResponse(BaseModel):
    """Response from Expert Agent."""

    answer: str = Field(..., description="Answer to the question")
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)"
    )
    sources: list[str] = Field(default_factory=list, description="Source citations")
    recommendations: list[str] = Field(
        default_factory=list, description="Actionable recommendations"
    )
```

#### WorkflowStructure ✅ *Implemented*

**Implementation**:
```36:49:src/models/strategy.py
class WorkflowStructure(BaseModel):
    """Workflow structure planning."""

    jobs: list[WorkflowJob] = Field(default_factory=list, description="Workflow jobs")
    steps: list[WorkflowStep] = Field(
        default_factory=list, description="Global workflow steps"
    )
    runner: str = Field(default="ubuntu-latest", description="Default runner")
    caching: bool = Field(default=False, description="Enable dependency caching")
    quality_gate: bool = Field(default=True, description="Enable quality gate check")
    coverage_reporting: bool = Field(
        default=False, description="Enable coverage reporting"
    )
```

#### IntegrationResult ✅ *Implemented (Basic)*

**Current Implementation**:
```14:21:src/models/result.py
class IntegrationResult(BaseModel):
    """Result of integration attempt."""

    repository: str = Field(..., description="Repository name")
    success: bool = Field(..., description="Whether integration succeeded")
    errors: list[str] = Field(default_factory=list, description="List of errors")
    pr_url: str | None = Field(default=None, description="Pull request URL if created")
```

#### ExecutionResult ✅ *Implemented*

**Current Implementation**:
```23:31:src/models/result.py
class ExecutionResult(BaseModel):
    """Result of execution attempt."""

    success: bool = Field(..., description="Whether execution succeeded")
    pr_url: str | None = Field(default=None, description="Pull request URL if created")
    branch_name: str | None = Field(default=None, description="Branch name if created")
    workflow_path: str | None = Field(default=None, description="Workflow file path")
    errors: list[str] = Field(default_factory=list, description="List of errors")
```

#### ExecutionPreview ✅ *Implemented*

**Current Implementation**:
```33:43:src/models/result.py
class ExecutionPreview(BaseModel):
    """Preview of execution without creating files."""

    workflow_content: str = Field(..., description="Generated workflow content")
    branch_name: str = Field(..., description="Proposed branch name")
    pr_title: str = Field(..., description="Proposed PR title")
    pr_description: str = Field(..., description="Proposed PR description")
    secrets_to_create: list[str] = Field(
        default_factory=list, description="Secrets that would be created"
    )
```

#### FailureType ✅ *Implemented*

**Implementation**:
```46:54:src/models/result.py
class FailureType(str, Enum):
    """Failure type enumeration."""

    SECRET_MISSING = "secret_missing"
    CONFIG_ERROR = "config_error"
    SCANNER_ERROR = "scanner_error"
    AUTH_ERROR = "auth_error"
    NETWORK_ERROR = "network_error"
    UNKNOWN = "unknown"
```

#### FailureAnalysis ✅ *Implemented*

**Implementation**:
```70:77:src/models/result.py
class FailureAnalysis(BaseModel):
    """Failure analysis model."""

    failure_type: FailureType = Field(..., description="Type of failure")
    error_message: str = Field(..., description="Error message")
    log_excerpt: str = Field(..., description="Relevant log excerpt")
    root_cause: str = Field(..., description="Root cause analysis")
    suggested_fix: str = Field(..., description="Suggested fix")
```

#### WorkflowFix ✅ *Implemented*

**Implementation**:
```80:92:src/models/result.py
class WorkflowFix(BaseModel):
    """Workflow fix model."""

    type: Literal["add_secret", "fix_config", "fix_scanner", "fix_path", "other"] = Field(
        ..., description="Type of fix"
    )
    description: str = Field(..., description="Fix description")
    workflow_changes: dict[str, Any] = Field(
        default_factory=dict, description="Workflow changes"
    )
    new_workflow_content: str | None = Field(
        default=None, description="New workflow content"
    )
```

#### RemediationPlan ✅ *Implemented*

**Implementation**:
```95:101:src/models/result.py
class RemediationPlan(BaseModel):
    """Remediation plan model."""

    failure_analysis: FailureAnalysis = Field(..., description="Failure analysis")
    fixes: list[WorkflowFix] = Field(default_factory=list, description="Fixes to apply")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    explanation: str = Field(..., description="Explanation of remediation plan")
```

#### RemediationResult ✅ *Implemented*

**Implementation**:
```104:117:src/models/result.py
class RemediationResult(BaseModel):
    """Final remediation result."""

    success: bool = Field(..., description="Whether remediation succeeded")
    iterations: int = Field(..., description="Number of iterations")
    final_status: Literal["success", "failure", "max_iterations"] = Field(
        ..., description="Final status"
    )
    failure_history: list[FailureAnalysis] = Field(
        default_factory=list, description="Failure history"
    )
    applied_fixes: list[WorkflowFix] = Field(
        default_factory=list, description="Applied fixes"
    )
```

#### PipelineStatus ✅ *Implemented*

**Implementation**:
```57:67:src/models/result.py
class PipelineStatus(BaseModel):
    """Pipeline status model."""

    status: Literal["success", "failure", "in_progress", "cancelled"] = Field(
        ..., description="Pipeline status"
    )
    run_id: int | None = Field(default=None, description="Workflow run ID")
    failed_jobs: list[dict[str, Any]] = Field(
        default_factory=list, description="Failed jobs"
    )
    logs: str | None = Field(default=None, description="Job logs")
```

#### PreflightResult ✅ *Implemented*

**Current Implementation**:
```5:12:src/models/result.py
class PreflightResult(BaseModel):
    """Preflight check result."""

    check_name: str = Field(..., description="Name of the check")
    success: bool = Field(..., description="Whether the check passed")
    message: str = Field(..., description="Human-readable message")
    error: str | None = Field(default=None, description="Error message if check failed")
```

#### ProgressUpdate ✅ *Implemented*

**Implementation**:
```121:131:src/models/result.py
class ProgressUpdate(BaseModel):
    """Progress update model."""

    current: int = Field(..., description="Current item number")
    total: int = Field(..., description="Total items")
    repository: str = Field(..., description="Repository name")
    status: Literal[
        "analyzing", "strategizing", "executing", "remediating", "complete", "error"
    ] = Field(..., description="Current status")
    message: str = Field(..., description="Status message")
```

#### ExecutionStatistics ✅ *Implemented*

**Implementation**:
```133:148:src/models/result.py
class ExecutionStatistics(BaseModel):
    """Statistics about execution."""

    average_analysis_time: float = Field(default=0.0, description="Average analysis time in seconds")
    average_strategy_time: float = Field(default=0.0, description="Average strategy time in seconds")
    average_execution_time: float = Field(default=0.0, description="Average execution time in seconds")
    average_remediation_iterations: float = Field(
        default=0.0, description="Average remediation iterations"
    )
    scanner_distribution: dict[str, int] = Field(
        default_factory=dict, description="Scanner type distribution"
    )
    failure_type_distribution: dict[str, int] = Field(
        default_factory=dict, description="Failure type distribution"
    )
```

#### ExecutionSummary ✅ *Implemented*

**Implementation**:
```150:170:src/models/result.py
class ExecutionSummary(BaseModel):
    """Comprehensive execution summary."""

    total_repositories: int = Field(..., description="Total number of repositories")
    successful: int = Field(..., description="Number of successful integrations")
    failed: int = Field(..., description="Number of failed integrations")
    skipped: int = Field(default=0, description="Number of skipped repositories")
    preflight_results: list[PreflightResult] = Field(
        default_factory=list, description="Preflight check results"
    )
    results: list[IntegrationResult] = Field(
        default_factory=list, description="Integration results"
    )
    start_time: datetime = Field(..., description="Execution start time")
    end_time: datetime | None = Field(default=None, description="Execution end time")
    duration_seconds: float = Field(default=0.0, description="Duration in seconds")
    statistics: ExecutionStatistics = Field(
        default_factory=ExecutionStatistics, description="Execution statistics"
    )
```

### Learning System Models

#### WorkflowTemplate ✅ *Implemented*

**Implementation**:
```9:24:src/models/learning.py
class WorkflowTemplate(BaseModel):
    """Stored workflow template."""

    id: str = Field(default_factory=lambda: str(uuid4()), description="Template ID")
    repository_type: str = Field(..., description="Repository type identifier")
    scanner_type: str = Field(..., description="Scanner type")
    languages: list[str] = Field(default_factory=list, description="Programming languages")
    build_systems: list[str] = Field(default_factory=list, description="Build systems")
    project_structure: str = Field(..., description="Project structure type")
    workflow_content: str = Field(..., description="Workflow YAML content")
    success_count: int = Field(default=0, description="Number of successful uses")
    failure_count: int = Field(default=0, description="Number of failed uses")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    last_used: datetime | None = Field(default=None, description="Last usage timestamp")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
```

#### IntegrationInsight ✅ *Implemented*

**Implementation**:
```26:37:src/models/learning.py
class IntegrationInsight(BaseModel):
    """Integration insight model."""

    id: str = Field(default_factory=lambda: str(uuid4()), description="Insight ID")
    repository_type: str = Field(..., description="Repository type")
    scanner_type: str = Field(..., description="Scanner type used")
    success: bool = Field(..., description="Whether integration succeeded")
    key_findings: list[str] = Field(default_factory=list, description="Key findings")
    recommendations: list[str] = Field(default_factory=list, description="Recommendations")
    timestamp: datetime = Field(default_factory=datetime.now, description="Timestamp")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
```

#### Pattern ✅ *Implemented*

**Implementation**:
```39:48:src/models/learning.py
class Pattern(BaseModel):
    """Common pattern model."""

    pattern_type: str = Field(..., description="Pattern type")
    description: str = Field(..., description="Pattern description")
    frequency: int = Field(default=0, description="Pattern frequency")
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="Success rate")
    examples: list[str] = Field(default_factory=list, description="Example instances")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
```

#### SuccessStatistics ✅ *Implemented*

**Implementation**:
```50:61:src/models/learning.py
class SuccessStatistics(BaseModel):
    """Success statistics model."""

    repository_type: str = Field(..., description="Repository type")
    scanner_type: str = Field(..., description="Scanner type")
    total_attempts: int = Field(default=0, description="Total attempts")
    successful: int = Field(default=0, description="Successful attempts")
    failed: int = Field(default=0, description="Failed attempts")
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="Success rate")
    average_iterations: float = Field(default=0.0, description="Average remediation iterations")
```

### State Models

State models use dataclasses for graph state management:

**ScannerState** ✅:
```15:25:src/graphs/scanner_graph.py
@dataclass
class ScannerState:
    """State for scanner workflow."""

    repository_info: RepositoryInfo | None = None
    cloned_path: Path | None = None
    repository_context: RepositoryContext | None = None
    temp_dir: Path | None = None
    config: AgentConfig | None = None
    errors: list[str] = field(default_factory=list)
```

**StrategistState** ✅:
Defined in `src/graphs/strategy_graph.py` with fields for context, strategy, and expert consultations.

**ExecutorState** ✅:
```44:57:src/models/repository.py
@dataclass
class ExecutorState:
    """State for executor workflow."""

    strategy: "SonarQubeStrategy | None" = None
    repository_context: "RepositoryContext | None" = None
    workflow_content: str | None = None
    branch_name: str | None = None
    pr_url: str | None = None
    dry_run: bool = False
    update_existing: bool = False
    config: "AgentConfig | None" = None
    errors: list[str] = field(default_factory=list)
```

**RemediationState** ✅:
```59:76:src/models/repository.py
@dataclass
class RemediationState:
    """State for remediation workflow."""

    pr_url: str | None = None
    workflow_path: str = ".github/workflows/sonarcloud.yml"
    iteration_count: int = 0
    max_iterations: int = 5
    failure_history: list["FailureAnalysis"] = field(default_factory=list)
    current_fix: "WorkflowFix | None" = None
    applied_fixes: list["WorkflowFix"] = field(default_factory=list)
    repository_context: "RepositoryContext | None" = None
    strategy: "SonarQubeStrategy | None" = None
    config: "AgentConfig | None" = None
    errors: list[str] = field(default_factory=list)
    run_id: int | None = None
    branch_name: str | None = None
```

**Planned IntegrationState** ⏳:
```python
@dataclass
class IntegrationState:
    """State for integration workflow."""
    repository_context: RepositoryContext | None = None
    strategy: SonarQubeStrategy | None = None
    pr_url: str | None = None
    workflow_path: Path | None = None
    iteration_count: int = 0
```

---

## Execution Flow

### Main Execution Graph

**Scanner Graph (Implemented)** ✅:
```
Start
  │
  ▼
CloneRepository
  │
  ▼
AnalyzeRepository ──► End (RepositoryContext)
```

**Strategy Graph (Implemented)** ✅:
```
Start
  │
  ▼
AnalyzeContext
  │
  ▼
SelectScanner
  │
  ▼
GenerateProjectKey
  │
  ▼
CreateStrategy
  │
  ├─► (confidence < threshold) ──► ConsultExpert ──► EnsureProject ──► End
  │
  └─► (confidence >= threshold) ──► EnsureProject ──► End (SonarQubeStrategy)
```

**Executor Graph (Implemented)** ✅:
```
Start
  │
  ▼
GenerateWorkflow
  │ (checks for matching templates first)
  │
  ▼
ValidateWorkflow
  │
  ├─► (dry_run) ──► End (ExecutionResult)
  │
  └─► CreateBranch
      │
      ▼
      CreateWorkflowFile
      │
      ▼
      CreateSecret
      │
      ▼
      CreatePullRequest
      │
      ▼
      (Learning: Capture template if successful) ──► End (ExecutionResult)
```

**Remediation Graph (Implemented)** ✅:
```
Start
  │
  ▼
MonitorPipeline
  │
  ├─► (max_iterations reached) ──► End (RemediationResult)
  │
  └─► CheckStatus
      │
      ├─► (success) ──► End (RemediationResult)
      │
      ├─► (in_progress) ──► CheckStatus (wait and retry)
      │
      └─► (failure) ──► DetectFailure
          │
          ├─► (not SonarQube-related) ──► End (RemediationResult)
          │
          └─► AnalyzeFailure
              │
              ▼
              GenerateFix
              │
              ▼
              ApplyFix
              │
              ▼
              MonitorPipeline (loop)
```

**Full Integration Graph (Planned)** ⏳:
```
Start
  │
  ▼
PreflightChecks ──┐
  │                │
  ▼                │
DiscoverRepositories│
  │                │
  ▼                │
FilterRepositories │
  │                │
  ▼                │
AnalyzeRepository ─┘
  │
  ▼
CreateStrategy
  │
  ▼
ExecuteStrategy
  │
  ▼
MonitorPipeline
  │
  ├─► Success ──► End
  │
  └─► Failure ──► AnalyzeFailure
                    │
                    ▼
                  ApplyFix
                    │
                    ▼
                  MonitorPipeline (loop)
```

### Parallel Processing Flow

**Current Implementation** ✅:
```
CLI (analyze command)
  │
  └─► Parallel Orchestrator
      │
      ├─► Repository 1 ──► Scanner Graph ──► RepositoryContext ──► Progress Update
      │
      ├─► Repository 2 ──► Scanner Graph ──► RepositoryContext ──► Progress Update
      │
      ├─► Repository 3 ──► Scanner Graph ──► RepositoryContext ──► Progress Update
      │
      └─► Repository N ──► Scanner Graph ──► RepositoryContext ──► Progress Update
          │
          ▼
      Result Aggregator ──► ExecutionSummary ──► Output Formatter
```

**Implementation**:
The parallel processing is now handled by the orchestrator module:
```36:92:src/orchestrator/parallel_orchestrator.py
async def process_repositories_parallel(
    repositories: list[str],
    processor: Callable[[str], Awaitable[IntegrationResult]],
    config: AgentConfig,
    quiet: bool = False,
) -> list[IntegrationResult]:
    """Process multiple repositories in parallel with progress reporting."""
    # ... implementation with progress reporting ...
```

**Remediation Flow** ✅:
```
CLI (remediate command)
  │
  ├─► Extract PR URL ──► Get Repository Context ──► Get Strategy
  │
  └─► Remediation Graph
      │
      ├─► MonitorPipeline ──► CheckStatus ──► DetectFailure
      │
      ├─► AnalyzeFailure ──► GenerateFix ──► ApplyFix
      │
      └─► Loop (up to max_iterations)
```

**Future Implementation** ⏳:
```
Orchestrator
  │
  ├─► Repository 1 ──► Scanner ──► Strategist ──► Executor ──► Remediation
  │
  ├─► Repository 2 ──► Scanner ──► Strategist ──► Executor ──► Remediation
  │
  ├─► Repository 3 ──► Scanner ──► Strategist ──► Executor ──► Remediation
  │
  └─► Repository N ──► Scanner ──► Strategist ──► Executor ──► Remediation
```

### Agent Communication Flow ✅ *Implemented*

**Communication Infrastructure**:
```8:39:src/agents/communication.py
@dataclass
class AgentMessage:
    """Message between agents."""

    from_agent: str
    to_agent: str
    message: str
    context: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AgentConversation:
    """Track conversation history between agents."""

    messages: list[AgentMessage] = field(default_factory=list)
    max_depth: int = 10
    current_depth: int = 0

    def add_message(self, message: AgentMessage) -> None:
        """Add message to conversation."""
        self.messages.append(message)
        self.current_depth += 1

    def prevent_loops(self) -> bool:
        """Check if conversation depth exceeds max depth."""
        return self.current_depth >= self.max_depth

    def get_recent_messages(self, count: int = 5) -> list[AgentMessage]:
        """Get recent messages."""
        return self.messages[-count:] if len(self.messages) > count else self.messages
```

**Communication Pattern**:
```
Strategist Agent
  │
  │ (needs guidance via consult_expert_tool)
  │
  ▼
Expert Agent
  │
  │ (provides ExpertResponse with recommendations)
  │
  ▼
Strategist Agent (continues with guidance, adds to expert_consultations)
```

---

## Technology Stack

### Core Framework

- **Python 3.13+**: Primary language ✅
- **UV**: Package manager ✅
- **pydantic-ai**: LLM agent framework ✅ *Implemented* (Strategist Agent, Expert Agent)
- **pydantic-graph**: Graph-based orchestration ✅ *Implemented* (Scanner Graph, Strategy Graph)
- **pydantic**: Data validation and models ✅

### LLM Integration
- **Supported Models**:
  - Any model supported by pydantic-ai
  - Anthropic Claude 4.5 Sonnet
  - OpenAI GPT-5
- **Model Selection**: Configurable via environment variables
- **Model API Keys**: Stored in environment variables

### CI/CD Platform Integration

- **httpx**: Async HTTP client for API calls ✅
- **tenacity**: Retry logic with exponential backoff ✅
- **GitHub API**: GitHub Actions integration ✅ *Basic implementation*
- **GitLab API**: GitLab CI integration ⏳ *Planned*
- **Azure DevOps API**: Azure Pipelines integration ⏳ *Planned*
- **Bitbucket API**: Bitbucket Pipelines integration ⏳ *Planned*

### Additional Libraries

- **click**: CLI framework ✅
- **asyncio**: Async/await support for parallel processing ✅
- **pathlib**: File system operations ✅
- **tenacity**: Retry logic library ✅
- **logfire**: Observability (optional) ⏳ *Planned*

### Testing Libraries

- **pytest**: Testing framework
- **pytest-asyncio**: Async test support
- **pytest-cov**: Code coverage reporting
- **respx**: HTTP response mocking for httpx clients

### Containerization

- **Docker**: Container runtime
- **Dockerfile**: Multi-stage build for production

---

## Design Patterns

### 1. Graph-Based Orchestration Pattern

Uses pydantic-graph for declarative workflow definition:

```python
@dataclass
class AnalyzeRepository(BaseNode[ScannerState]):
    repository_name: str
    
    async def run(self, ctx: GraphRunContext[ScannerState]) -> DetectLanguages:
        # Analysis logic
        return DetectLanguages()

integration_graph = Graph(
    nodes=[
        AnalyzeRepository,
        DetectLanguages,
        IdentifyBuildSystem,
        CreateStrategy,
        ExecuteStrategy,
        MonitorPipeline,
    ],
    state_type=ScannerState,
)
```

### 2. Agent Pattern with Tools

LLM agents use custom tools for external operations:

```python
async def consult_expert_agent(
    question: str,
    context: RepositoryContext,
) -> ExpertResponse:
    """Tool for consulting expert agent."""
    # Implementation
    pass

strategist_agent = Agent(
    model='openrouter:anthropic/claude-3.5-sonnet',
    output_type=SonarQubeStrategy,
    tools=[consult_expert_agent, validate_scanner],
    system_prompt='...',
)
```

### 3. Dependency Injection Pattern

Graph dependencies injected via `GraphDeps`:

```python
@dataclass
class AgentDeps:
    """Dependencies for agents."""
    sonarqube_client: SonarQubeClient
    github_client: GitHubClient
    expert_agent: Agent
    config: AgentConfig

@dataclass
class CreateStrategy(BaseNode[IntegrationState, AgentDeps]):
    async def run(
        self,
        ctx: GraphRunContext[IntegrationState, AgentDeps],
    ) -> ExecuteStrategy:
        # Access dependencies via ctx.deps
        strategy = await ctx.deps.expert_agent.run(...)
        return ExecuteStrategy()
```

### 4. State Persistence Pattern

State persistence for resumable execution:

```python
from pydantic_graph.persistence.file import FileStatePersistence

persistence = FileStatePersistence(Path('integration_state.json'))
persistence.set_graph_types(integration_graph)

async with integration_graph.iter(
    node=AnalyzeRepository(),
    state=IntegrationState(),
    persistence=persistence,
) as run:
    while True:
        node = await run.next()
        if isinstance(node, End):
            break
```

### 5. Functional Composition Pattern

Small, composable functions:

```python
def detect_languages(repo_path: Path) -> list[str]:
    """Detect programming languages in repository."""
    # < 20 lines
    pass

def identify_build_system(repo_path: Path, languages: list[str]) -> str:
    """Identify build system."""
    # < 20 lines
    pass

def analyze_repository(repo_path: Path) -> RepositoryContext:
    """Compose analysis functions."""
    languages = detect_languages(repo_path)
    build_system = identify_build_system(repo_path, languages)
    return RepositoryContext(
        languages=languages,
        build_systems=[build_system],
    )
```

---

## State Management

### Graph State

Graph state is managed through dataclasses passed to `GraphRunContext`:

```python
@dataclass
class IntegrationState:
    repository_context: RepositoryContext | None = None
    strategy: SonarQubeStrategy | None = None
    pr_url: str | None = None
    iteration_count: int = 0
```

### State Mutations

State mutations happen within node `run` methods:

```python
@dataclass
class CreateStrategy(BaseNode[IntegrationState]):
    async def run(self, ctx: GraphRunContext[IntegrationState]) -> ExecuteStrategy:
        # Mutate state
        ctx.state.strategy = await generate_strategy(ctx.state.repository_context)
        return ExecuteStrategy()
```

### State Persistence

State can be persisted for resumable execution:

```python
persistence = FileStatePersistence(Path('state.json'))
result = await graph.run(node, state=state, persistence=persistence)
```

---

## Error Handling

### Error Categories

1. **Configuration Errors**: Invalid tokens, missing environment variables
2. **API Errors**: Rate limits, authentication failures
3. **Analysis Errors**: Repository cloning failures, parsing errors
4. **Execution Errors**: PR creation failures, secret creation failures
5. **Remediation Errors**: Pipeline analysis failures, fix application failures

### Error Handling Strategy

```python
@dataclass
class AnalyzeRepository(BaseNode[ScannerState]):
    async def run(self, ctx: GraphRunContext[ScannerState]) -> DetectLanguages | End:
        try:
            repo_path = await clone_repository(ctx.state.repository_name)
            ctx.state.cloned_path = repo_path
            return DetectLanguages()
        except CloneError as e:
            ctx.state.errors.append(f"Clone failed: {e}")
            return End(ErrorResult(str(e)))
        except Exception as e:
            ctx.state.errors.append(f"Unexpected error: {e}")
            return End(ErrorResult(str(e)))
```

### Retry Logic

```python
async def with_retry(
    func: Callable,
    max_retries: int = 3,
    backoff: float = 1.0,
) -> Any:
    """Retry function with exponential backoff."""
    for attempt in range(max_retries):
        try:
            return await func()
        except RetryableError as e:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(backoff * (2 ** attempt))
```

---

## Security Architecture

### Secret Management

- **Never log secrets**: All secret values are masked in logs
- **Secure APIs**: Use platform-specific secret management APIs
- **Environment variables**: All secrets provided via environment variables
- **No hardcoding**: No secrets in code or configuration files

### Input Validation

- **Pydantic validation**: All inputs validated via Pydantic models
- **Path sanitization**: All file paths validated and sanitized
- **API input validation**: All API inputs validated before sending

### Authentication

- **Token-based**: All APIs use token-based authentication
- **Least privilege**: Tokens have minimum required permissions
- **Token rotation**: Support for token rotation (future enhancement)

### Security Best Practices

```python
def sanitize_path(path: str) -> Path:
    """Sanitize and validate file path."""
    # Prevent path traversal
    resolved = Path(path).resolve()
    # Validate it's within allowed directory
    if not str(resolved).startswith(str(ALLOWED_BASE)):
        raise SecurityError("Path outside allowed directory")
    return resolved
```

---

## Scalability Considerations

### Parallel Processing ✅ *Implemented*

- **Async/Await**: Full async support for concurrent operations ✅
- **Configurable workers**: Default 4 parallel workers, configurable ✅
- **Enable/Disable flag**: `enable_parallel` configuration option ✅
- **Semaphore-based throttling**: Control concurrent API calls ✅
- **Progress reporting**: Real-time progress updates with status tracking ✅
- **Result aggregation**: Thread-safe result collection ✅
- **Error handling**: Graceful error handling in parallel execution ✅

**Parallel Processing Utilities**:
The parallel processing utilities (`src/utils/parallel.py`) provide generic parallel processing with configurable workers and error handling. The orchestrator module (`src/orchestrator/parallel_orchestrator.py`) wraps these utilities with progress reporting and result aggregation.

**Implementation**:
```12:44:src/utils/parallel.py
async def process_items_parallel(
    items: list[T],
    processor: Callable[[T], Awaitable[R]],
    config: AgentConfig,
    error_handler: Optional[Callable[[T, Exception], R]] = None,
) -> list[R]:
    """Process items in parallel with configurable workers."""
    if not config.enable_parallel or len(items) == 1:
        # Sequential processing when disabled or single item
        ...
    # Parallel processing with semaphore throttling
    ...
```

### Memory Management ✅ *Implemented*

- **Shallow clones**: Use shallow git clones to reduce memory ✅
- **Streaming**: Stream large API responses ✅
- **Cleanup**: Clean up cloned repositories after processing ✅

**Implementation**:
```27:32:src/agents/scanner.py
cloned_path = await clone_repository(
    repo_info.url,
    clone_path,
    shallow=True,
    branch=repo_info.default_branch,
    github_token=config.github_token if config else None,
)
```

```55:59:src/agents/scanner.py
finally:
    from ..tools.repository_cloning import cleanup_repository

    if cloned_path.exists():
        cleanup_repository(cloned_path)
```

### Rate Limiting

- **API rate limits**: Respect platform API rate limits
- **Exponential backoff**: Retry with exponential backoff
- **Request queuing**: Queue requests when rate limited

```python
class RateLimitedClient:
    """Client with rate limiting."""
    def __init__(self, max_requests_per_second: float = 10.0):
        self.rate_limiter = asyncio.Semaphore(int(max_requests_per_second))
        self.min_interval = 1.0 / max_requests_per_second
    
    async def request(self, *args, **kwargs):
        async with self.rate_limiter:
            await asyncio.sleep(self.min_interval)
            return await self._make_request(*args, **kwargs)
```

### Caching

- **Repository analysis cache**: Cache repository analysis results
- **Expert agent cache**: Cache expert agent responses
- **Strategy cache**: Cache strategies for similar repositories

---

## Implementation Guidelines

### Module Structure

**Current Structure** ✅:
```
src/
├── models/              # Pydantic models ✅
│   ├── __init__.py
│   ├── config.py       ✅
│   ├── repository.py   ✅
│   ├── strategy.py     ✅
│   └── result.py       ✅
├── clients/              # API clients ✅
│   ├── __init__.py
│   ├── base.py         ✅
│   ├── github.py        ✅
│   └── sonarqube.py     ✅
├── utils/                # Utility functions ✅
│   ├── __init__.py
│   └── validation.py    ✅
└── cli/                  # CLI interface ✅
    ├── __init__.py
    └── main.py          ✅
```

**Planned Structure** ⏳:
```
src/
├── agents/              # Agent implementations (planned)
│   ├── __init__.py
│   ├── scanner.py
│   ├── strategist.py
│   ├── executor.py
│   ├── remediation.py
│   └── expert.py
├── graphs/              # Graph definitions (planned)
│   ├── __init__.py
│   └── integration.py
└── tools/                # Analysis tools (planned)
    ├── __init__.py
    ├── repository_analysis.py
    └── workflow_generator.py
```

### Code Organization Principles

1. **Single Responsibility**: Each module has one clear purpose
2. **Small Modules**: Modules < 300 lines
3. **Small Functions**: Functions < 20 lines
4. **Type Hints**: All functions have type hints
5. **Pydantic Models**: All data structures use Pydantic
6. **Docstrings**: Only for complex or non-obvious code
7. **Functional Style**: Prefer pure functions, immutable data

### Testing Strategy

- **pytest**: Testing framework
- **pytest-asyncio**: Async test support
- **respx**: HTTP response mocking for httpx clients
- **Fixtures**: Use pytest fixtures for setup/teardown
- **Functional Tests**: Test expected behavior, not implementation
- **Test Location**: Tests in `tests/` directory
- **Coverage Target**: 80%+ code coverage
- **Test Execution**: Run tests with `docker compose run --build test`

#### HTTP Mocking with respx

All HTTP client tests use `respx` for mocking HTTP responses. This provides a clean, declarative way to mock httpx requests:

```python
import respx
import httpx

@pytest.mark.asyncio
@respx.mock
async def test_api_call():
    respx.get("https://api.example.com/endpoint").mock(
        return_value=httpx.Response(200, json={"data": "value"})
    )
    
    # Test code that makes HTTP requests
    result = await client.make_request()
    
    assert result == expected_value
    assert respx.calls.call_count == 1
```

---

## Future Architecture Considerations

### Phase 2 Enhancements

1. **Vector Store**: Upgrade from in-memory to FAISS/Chroma for RAG
2. **Template System**: Learn and reuse successful workflow templates
3. **ML Models**: Train models on success patterns
4. **Web UI**: Add web interface for centralized management

### Phase 3 Enhancements

1. **Distributed Execution**: Support distributed agent execution
2. **Event-Driven**: Event-driven architecture for scalability
3. **Database**: Persistent storage for state and history
4. **Metrics**: Comprehensive metrics and observability

---

## Appendix

### A. Graph Execution Example

```python
async def run_integration(repository: str) -> IntegrationResult:
    """Run integration workflow for a repository."""
    state = IntegrationState()
    graph = create_integration_graph()
    
    result = await graph.run(
        node=AnalyzeRepository(repository_name=repository),
        state=state,
    )
    
    return result.output
```

### B. Agent Communication Example

```python
async def strategist_with_expert_consultation(
    repository_context: RepositoryContext,
) -> SonarQubeStrategy:
    """Strategist agent consulting expert agent."""
    strategist = create_strategist_agent()
    
    # Strategist can call expert agent via tool
    result = await strategist.run(
        format_repository_context(repository_context),
        tools=[consult_expert_agent],
    )
    
    return result.output
```

### C. State Persistence Example

```python
async def resumable_integration():
    """Integration with state persistence."""
    persistence = FileStatePersistence(Path('integration.json'))
    graph = create_integration_graph()
    persistence.set_graph_types(graph)
    
    if snapshot := await persistence.load_next():
        state = snapshot.state
        node = snapshot.node
    else:
        state = IntegrationState()
        node = AnalyzeRepository(repository_name="example/repo")
    
    async with graph.iter(node, state=state, persistence=persistence) as run:
        while True:
            node = await run.next()
            if isinstance(node, End):
                break
```

---

**Document Version**: 1.6  
**Last Updated**: December 2024  
**Implementation Status**: Milestone 7 Complete - Learning System

**Key Updates in v1.6**:
- Added Learning System documentation (template storage, capture, matching, reuse, similarity calculation)
- Added Learning Orchestrator documentation
- Added Learning System data models (WorkflowTemplate, IntegrationInsight, Pattern, SuccessStatistics)
- Added new CLI commands (templates, insights, statistics)
- Updated workflow generator to include template reuse integration
- Updated module structure to reflect learning system components
- Updated milestone status to Milestone 7

**Key Updates in v1.5**:
- Added Orchestrator Module documentation (parallel processing, progress reporting, result aggregation)
- Added Output Formatters documentation (JSON and Markdown formatters)
- Added Utility Modules documentation (error handling, parallel processing, progress reporting, statistics, semaphore)
- Added new data models (ProgressUpdate, ExecutionStatistics, ExecutionSummary)
- Updated AgentConfig model to include `enable_parallel` field
- Updated parallel processing flow documentation
- Updated module structure to reflect all implemented components

**Key Updates in v1.4**:
- Added Remediation Agent implementation details
- Added Remediation Graph workflow documentation
- Added Remediation Tools documentation (pipeline monitoring, failure detection/analysis, fix generation/application)
- Added remediation-related data models (FailureType, FailureAnalysis, WorkflowFix, RemediationPlan, RemediationResult, PipelineStatus, RemediationState)
- Updated GitHub client documentation with workflow monitoring functions
- Added `remediate` CLI command documentation
- Updated execution flow diagrams with remediation workflow
- Updated module structure to reflect remediation components
- Updated milestone status to Milestone 5

**Key Updates in v1.3**:
- Added Executor Agent implementation details
- Added Executor Graph workflow documentation
- Added Execution Tools documentation (workflow generation, branch/PR management, etc.)
- Updated module structure to reflect all implemented components
- Added ExecutionResult and ExecutionPreview data models
- Updated execution flow diagrams
- Updated CLI commands documentation

