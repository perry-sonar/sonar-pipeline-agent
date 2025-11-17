# Architecture Document
## SonarQube Pipeline Agent

**Version:** 1.0  
**Date:** December 2024  
**Status:** Active Development  
**Current Milestone:** Milestone 1 - Foundation & Infrastructure Setup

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

### Current Implementation (Milestone 1 - Foundation)

**Implemented Components:**
- ✅ **CLI Interface**: Click-based CLI with `config`, `preflight`, and `integrate` commands
- ✅ **Configuration Management**: `AgentConfig` model with environment variable loading and validation
- ✅ **API Clients**: Basic HTTP clients for GitHub and SonarQube with retry logic
- ✅ **Preflight Checks**: Comprehensive validation of connectivity and authentication
- ✅ **Data Models**: Core Pydantic models (`AgentConfig`, `RepositoryContext`, `SonarQubeStrategy`, `PreflightResult`, `IntegrationResult`)
- ✅ **Docker Setup**: Containerization with Dockerfile

**Module Structure (Current):**
```
src/
├── models/              # Pydantic models ✅
│   ├── config.py        # AgentConfig ✅
│   ├── repository.py    # RepositoryContext (basic) ✅
│   ├── strategy.py      # SonarQubeStrategy (basic) ✅
│   └── result.py        # PreflightResult, IntegrationResult ✅
├── clients/              # API clients ✅
│   ├── base.py          # HTTP client utilities with retry ✅
│   ├── github.py        # GitHub API client ✅
│   └── sonarqube.py     # SonarQube API client ✅
├── utils/                # Utility functions ✅
│   └── validation.py    # PreflightChecker ✅
└── cli/                  # CLI interface ✅
    └── main.py          # Click CLI commands ✅
```

### Planned Implementation (Future Milestones)

**Not Yet Implemented:**
- ⏳ **Agent Layer**: Scanner, Strategist, Executor, Remediation, Expert agents
- ⏳ **Graph Orchestration**: pydantic-graph based workflow execution
- ⏳ **Repository Analysis**: Language detection, build system identification
- ⏳ **Workflow Generation**: CI/CD workflow file creation
- ⏳ **PR Management**: Branch creation, PR opening, secret management
- ⏳ **Pipeline Monitoring**: CI/CD pipeline status tracking
- ⏳ **RAG System**: Expert agent knowledge base
- ⏳ **Parallel Processing**: Multi-repository parallel execution

**Future Module Structure (Planned):**
```
src/
├── agents/              # Agent implementations (planned)
│   ├── scanner.py
│   ├── strategist.py
│   ├── executor.py
│   ├── remediation.py
│   └── expert.py
├── graphs/              # Graph definitions (planned)
│   └── integration.py
└── tools/                # Analysis tools (planned)
    ├── repository_analysis.py
    └── workflow_generator.py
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
2. **Orchestration Layer**: Graph-based agent coordination ⏳ *Planned*
3. **Agent Layer**: Specialized AI agents (Scanner, Strategist, Executor, Remediation, Expert) ⏳ *Planned*
4. **Integration Layer**: CI/CD platform APIs, SonarQube APIs ✅ *Partially Implemented*
5. **Data Layer**: State persistence, knowledge base ⏳ *Planned*

---

## Component Design

### 1. CLI Interface ✅ *Implemented*

**Purpose**: Command-line interface for interacting with the agent.

**Responsibilities**:
- Display configuration (with masked secrets)
- Run preflight checks
- Execute integration workflow (placeholder for future implementation)

**Implementation**:
```12:103:src/cli/main.py
@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """SonarQube Pipeline Agent - Intelligent CI/CD integration."""
    pass


@cli.command()
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def config(output_format: str) -> None:
    """Show current configuration (secrets masked)."""
    # ... implementation ...

@cli.command()
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="text",
    help="Output format",
)
def preflight(output_format: str) -> None:
    """Run preflight checks."""
    # ... implementation ...

@cli.command()
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Enable dry-run mode (preview without creating PRs)",
)
def integrate(dry_run: bool) -> None:
    """Run integration workflow (not yet implemented)."""
    click.echo("Integration workflow not yet implemented in Milestone 1")
```

### 2. Configuration Management ✅ *Implemented*

**Purpose**: Load and validate configuration from environment variables.

**Implementation**:
```6:61:src/models/config.py
class AgentConfig(BaseModel):
    """Configuration model with environment variable loading."""

    sonar_token: str = Field(..., description="SonarQube/SonarCloud authentication token")
    sonar_url: str | None = Field(
        default=None, description="SonarQube server URL (optional for SonarCloud)"
    )
    sonar_organization: str = Field(..., description="SonarQube organization key")
    github_token: str = Field(..., description="GitHub personal access token")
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
```

**GitHub Client**:
```4:24:src/clients/github.py
async def verify_token(token: str) -> bool:
    """Verify GitHub token authentication."""
    # ... implementation ...

async def get_user(token: str) -> dict:
    """Get authenticated user information."""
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

### 5. Orchestrator Agent ⏳ *Planned*

**Purpose**: Coordinates the entire integration workflow for one or more repositories.

**Responsibilities**:
- Execute preflight checks
- Discover and filter repositories
- Coordinate agent execution via graph
- Manage parallel processing
- Aggregate results and produce output

**Implementation Pattern** (Planned):
```python
@dataclass
class OrchestrationState:
    repositories: list[RepositoryContext]
    results: list[IntegrationResult]
    config: AgentConfig

@dataclass
class DiscoverRepositories(BaseNode[OrchestrationState]):
    async def run(self, ctx: GraphRunContext[OrchestrationState]) -> AnalyzeRepository | End:
        # Discover repositories from CI provider
        # Filter out existing integrations
        # Return next node
```

### 6. Scanner Agent (Agent 1) ⏳ *Planned*

**Purpose**: Deep analysis of repository structure, languages, and build systems.

**Responsibilities**:
- Clone repositories (shallow clones)
- Detect programming languages
- Identify build systems (Maven, Gradle, npm, dotnet, etc.)
- Detect test frameworks and coverage tools
- Analyze CI/CD configurations
- Identify project structure (monorepo, multi-module, single module)
- Create `RepositoryContext` object

**State Management**:
```python
@dataclass
class ScannerState:
    repository: RepositoryContext
    analysis_results: dict[str, Any]
    cloned_path: Path | None = None
```

**Graph Node Pattern**:
```python
@dataclass
class AnalyzeRepository(BaseNode[ScannerState]):
    repository_name: str
    
    async def run(self, ctx: GraphRunContext[ScannerState]) -> DetectLanguages | End:
        # Clone repository
        # Initialize RepositoryContext
        return DetectLanguages()
```

### 7. Strategist Agent (Agent 2) ⏳ *Planned*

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

**LLM Agent Pattern**:
```python
strategist_agent = Agent(
    model='openrouter:anthropic/claude-3.5-sonnet',
    output_type=SonarQubeStrategy,
    system_prompt='You are a SonarQube integration strategist...',
    tools=[consult_expert_agent, validate_scanner_choice],
)

@dataclass
class CreateStrategy(BaseNode[StrategistState]):
    async def run(self, ctx: GraphRunContext[StrategistState]) -> ExecuteStrategy | End:
        result = await strategist_agent.run(
            format_repository_context(ctx.state.repository_context),
            deps=ctx.deps,
        )
        ctx.state.strategy = result.output
        return ExecuteStrategy()
```

### 8. Executor Agent (Agent 3) ⏳ *Planned*

**Purpose**: Execute integration strategy by creating files, managing secrets, and opening PRs.

**Responsibilities**:
- Generate CI/CD workflow files (YAML)
- Create appropriately named branches
- Generate professional PR titles and descriptions
- Create or update workflow files
- Create SONAR_TOKEN secret
- Open pull request
- Handle existing PRs

**Implementation Pattern**:
```python
@dataclass
class ExecuteStrategy(BaseNode[ExecutorState]):
    async def run(self, ctx: GraphRunContext[ExecutorState]) -> MonitorPipeline | End:
        # Generate workflow YAML
        workflow_content = generate_workflow(ctx.state.strategy)
        
        # Create branch and commit
        branch_name = await create_branch(ctx.state.repository)
        await commit_workflow(ctx.state.repository, workflow_content, branch_name)
        
        # Create secret
        await create_secret(ctx.state.repository, 'SONAR_TOKEN')
        
        # Open PR
        pr_url = await open_pull_request(ctx.state.repository, branch_name)
        ctx.state.pr_url = pr_url
        
        return MonitorPipeline()
```

### 9. Remediation Agent (Agent 4) ⏳ *Planned*

**Purpose**: Monitor pipeline executions and automatically fix SonarQube-related failures.

**Responsibilities**:
- Monitor PR pipeline executions
- Detect SonarQube-related failures
- Retrieve job logs
- Analyze failures using LLM
- Categorize failure types
- Generate fix recommendations
- Apply fixes to workflow files
- Support up to 5 refinement iterations

**State Management**:
```python
@dataclass
class RemediationState:
    pr_url: str
    iteration_count: int = 0
    max_iterations: int = 5
    failure_history: list[FailureAnalysis] = field(default_factory=list)
    workflow_path: Path
```

**Graph Pattern**:
```python
@dataclass
class MonitorPipeline(BaseNode[RemediationState]):
    async def run(self, ctx: GraphRunContext[RemediationState]) -> AnalyzeFailure | End:
        if ctx.state.iteration_count >= ctx.state.max_iterations:
            return End(FailureResult("Max iterations reached"))
        
        # Wait for pipeline completion
        status = await check_pipeline_status(ctx.state.pr_url)
        
        if status == "success":
            return End(SuccessResult())
        elif status == "failure":
            return AnalyzeFailure()
        else:
            # Still running, wait and retry
            await asyncio.sleep(calculate_wait_time(ctx.state))
            return MonitorPipeline()
```

### 10. Expert Agent ⏳ *Planned*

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

**RAG Implementation**:
```python
expert_agent = Agent(
    model='openrouter:anthropic/claude-3.5-sonnet',
    output_type=ExpertResponse,
    system_prompt='You are a SonarQube expert...',
    tools=[search_documentation, validate_config],
)

async def consult_expert_agent(
    question: str,
    context: RepositoryContext | None = None,
) -> ExpertResponse:
    """Consult the expert agent with a question."""
    result = await expert_agent.run(
        question,
        deps=context,
    )
    return result.output
```

---

## Data Models

All data models are defined using Pydantic and placed in `src/models/`.

### Core Models

#### RepositoryContext ✅ *Implemented (Basic)*

**Current Implementation**:
```5:16:src/models/repository.py
class RepositoryContext(BaseModel):
    """Basic repository context structure."""

    name: str = Field(..., description="Repository name")
    full_name: str = Field(..., description="Full repository name (owner/repo)")
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"] = Field(
        ..., description="CI/CD provider"
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional repository metadata"
    )
```

**Planned Expansion** (Future Milestones):
```python
class RepositoryContext(BaseModel):
    """Comprehensive repository analysis context."""
    name: str
    full_name: str
    languages: list[str]  # ⏳ Planned
    build_systems: list[str]  # ⏳ Planned
    test_frameworks: list[str]  # ⏳ Planned
    coverage_tools: list[str]  # ⏳ Planned
    project_structure: Literal["monorepo", "multi-module", "single-module"]  # ⏳ Planned
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"]
    existing_ci_files: list[str]  # ⏳ Planned
    dependencies: dict[str, str]  # ⏳ Planned
    metadata: dict[str, Any]
```

#### SonarQubeStrategy ✅ *Implemented (Basic)*

**Current Implementation**:
```5:16:src/models/strategy.py
class SonarQubeStrategy(BaseModel):
    """Basic SonarQube integration strategy structure."""

    scanner_type: Literal[
        "dotnet-sonarscanner",
        "maven-sonarscanner",
        "sonarqube-scan-action",
        "sonar-scanner-cli",
    ] = Field(..., description="SonarQube scanner type")
    project_key: str = Field(..., description="SonarQube project key")
    organization_key: str = Field(..., description="SonarQube organization key")
```

**Planned Expansion** (Future Milestones):
```python
class SonarQubeStrategy(BaseModel):
    """Integration strategy for SonarQube."""
    scanner_type: Literal[...]
    project_key: str
    organization_key: str
    workflow_structure: WorkflowStructure  # ⏳ Planned
    configuration: dict[str, Any]  # ⏳ Planned
    confidence_score: float = Field(ge=0.0, le=1.0)  # ⏳ Planned
    risks: list[str]  # ⏳ Planned
    expert_consultations: list[ExpertResponse]  # ⏳ Planned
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

**Planned Expansion** (Future Milestones):
```python
class IntegrationResult(BaseModel):
    """Result of integration attempt."""
    repository: str
    success: bool
    pr_url: str | None = None
    strategy: SonarQubeStrategy | None = None  # ⏳ Planned
    errors: list[str] = Field(default_factory=list)
    remediation_iterations: int = 0  # ⏳ Planned
    final_status: Literal["success", "failure", "max_iterations"] | None = None  # ⏳ Planned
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

### State Models

State models use dataclasses for graph state management:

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

### Agent Communication Flow

```
Strategist Agent
  │
  │ (needs guidance)
  │
  ▼
Expert Agent
  │
  │ (provides recommendation)
  │
  ▼
Strategist Agent (continues with guidance)
```

---

## Technology Stack

### Core Framework

- **Python 3.13+**: Primary language ✅
- **UV**: Package manager ✅
- **pydantic-ai**: LLM agent framework ⏳ *Planned*
- **pydantic-graph**: Graph-based orchestration ⏳ *Planned*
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

### Parallel Processing

- **Async/Await**: Full async support for concurrent operations
- **Configurable workers**: Default 4 parallel workers, configurable
- **Semaphore-based throttling**: Control concurrent API calls

```python
async def process_repositories_parallel(
    repositories: list[str],
    max_workers: int = 4,
) -> list[IntegrationResult]:
    """Process repositories in parallel."""
    semaphore = asyncio.Semaphore(max_workers)
    
    async def process_one(repo: str) -> IntegrationResult:
        async with semaphore:
            return await process_repository(repo)
    
    tasks = [process_one(repo) for repo in repositories]
    return await asyncio.gather(*tasks)
```

### Memory Management

- **Shallow clones**: Use shallow git clones to reduce memory
- **Streaming**: Stream large API responses
- **Cleanup**: Clean up cloned repositories after processing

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

**Document Version**: 1.0  
**Last Updated**: December 2024  
**Implementation Status**: Milestone 1 Complete - Foundation & Infrastructure Setup

