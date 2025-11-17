# Architecture Document
## SonarQube Pipeline Agent

**Version:** 1.0  
**Date:** December 2024  
**Status:** Active Development

---

## Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Component Design](#component-design)
4. [Agent Architecture](#agent-architecture)
5. [Data Models](#data-models)
6. [Execution Flow](#execution-flow)
7. [Technology Stack](#technology-stack)
8. [Design Patterns](#design-patterns)
9. [State Management](#state-management)
10. [Error Handling](#error-handling)
11. [Security Architecture](#security-architecture)
12. [Scalability Considerations](#scalability-considerations)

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

1. **Presentation Layer**: CLI interface (Click)
2. **Orchestration Layer**: Graph-based agent coordination
3. **Agent Layer**: Specialized AI agents (Scanner, Strategist, Executor, Remediation, Expert)
4. **Integration Layer**: CI/CD platform APIs, SonarQube APIs
5. **Data Layer**: State persistence, knowledge base

---

## Component Design

### 1. Orchestrator Agent

**Purpose**: Coordinates the entire integration workflow for one or more repositories.

**Responsibilities**:
- Execute preflight checks
- Discover and filter repositories
- Coordinate agent execution via graph
- Manage parallel processing
- Aggregate results and produce output

**Implementation Pattern**:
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

### 2. Scanner Agent (Agent 1)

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

### 3. Strategist Agent (Agent 2)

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

### 4. Executor Agent (Agent 3)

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

### 5. Remediation Agent (Agent 4)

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

### 6. Expert Agent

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

#### RepositoryContext
```python
from pydantic import BaseModel, Field
from typing import Literal

class RepositoryContext(BaseModel):
    """Comprehensive repository analysis context."""
    name: str
    full_name: str
    languages: list[str]
    build_systems: list[str]
    test_frameworks: list[str]
    coverage_tools: list[str]
    project_structure: Literal["monorepo", "multi-module", "single-module"]
    ci_provider: Literal["github", "gitlab", "azure-devops", "bitbucket"]
    existing_ci_files: list[str]
    dependencies: dict[str, str]
    metadata: dict[str, Any]
```

#### SonarQubeStrategy
```python
class SonarQubeStrategy(BaseModel):
    """Integration strategy for SonarQube."""
    scanner_type: Literal[
        "dotnet-sonarscanner",
        "maven-sonarscanner",
        "sonarqube-scan-action",
        "sonar-scanner-cli"
    ]
    project_key: str
    organization_key: str
    workflow_structure: WorkflowStructure
    configuration: dict[str, Any]
    confidence_score: float = Field(ge=0.0, le=1.0)
    risks: list[str]
    expert_consultations: list[ExpertResponse]
```

#### IntegrationResult
```python
class IntegrationResult(BaseModel):
    """Result of integration attempt."""
    repository: str
    success: bool
    pr_url: str | None = None
    strategy: SonarQubeStrategy | None = None
    errors: list[str] = Field(default_factory=list)
    remediation_iterations: int = 0
    final_status: Literal["success", "failure", "max_iterations"] | None = None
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

- **Python 3.13+**: Primary language
- **UV**: Package manager
- **pydantic-ai**: LLM agent framework
- **pydantic-graph**: Graph-based orchestration
- **pydantic**: Data validation and models

### LLM Integration
- **Supported Models**:
  - Any model supported by pydantic-ai
  - Anthropic Claude 4.5 Sonnet
  - OpenAI GPT-5
- **Model Selection**: Configurable via environment variables
- **Model API Keys**: Stored in environment variables

### CI/CD Platform Integration

- **httpx**: Async HTTP client for API calls
- **GitHub API**: GitHub Actions integration
- **GitLab API**: GitLab CI integration
- **Azure DevOps API**: Azure Pipelines integration
- **Bitbucket API**: Bitbucket Pipelines integration

### Additional Libraries

- **click**: CLI framework
- **asyncio**: Async/await support for parallel processing
- **pathlib**: File system operations
- **logfire**: Observability (optional)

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

```
src/
├── models/              # Pydantic models
│   ├── __init__.py
│   ├── repository.py
│   ├── strategy.py
│   └── result.py
├── agents/              # Agent implementations
│   ├── __init__.py
│   ├── scanner.py
│   ├── strategist.py
│   ├── executor.py
│   ├── remediation.py
│   └── expert.py
├── graphs/              # Graph definitions
│   ├── __init__.py
│   └── integration.py
├── clients/              # API clients
│   ├── __init__.py
│   ├── github.py
│   ├── gitlab.py
│   ├── sonarqube.py
│   └── base.py
├── tools/                # Analysis tools
│   ├── __init__.py
│   ├── repository_analysis.py
│   └── workflow_generator.py
└── cli/                  # CLI interface
    ├── __init__.py
    └── main.py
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

