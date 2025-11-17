# Architecture Document
## SonarQube Pipeline Agent

**Version:** 1.2  
**Date:** December 2024  
**Status:** Active Development  
**Current Milestone:** Milestone 3 - Strategy Planning & Expert System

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

### Current Implementation (Milestone 3 - Strategy Planning & Expert System)

**Implemented Components:**
- ✅ **CLI Interface**: Click-based CLI with `config`, `preflight`, `discover`, `analyze`, `strategy`, and `integrate` commands
- ✅ **Configuration Management**: `AgentConfig` model with environment variable loading and validation
- ✅ **API Clients**: HTTP clients for GitHub and SonarQube with retry logic
- ✅ **Preflight Checks**: Comprehensive validation of connectivity and authentication
- ✅ **Data Models**: Core Pydantic models (`AgentConfig`, `RepositoryContext`, `RepositoryInfo`, `SonarQubeStrategy`, `ExpertResponse`, `WorkflowStructure`, `PreflightResult`, `IntegrationResult`)
- ✅ **Repository Discovery**: GitHub organization/user repository discovery with SonarQube integration filtering
- ✅ **Scanner Agent**: Full repository analysis agent with comprehensive analysis capabilities
- ✅ **Scanner Graph**: pydantic-graph based workflow for repository analysis
- ✅ **Strategist Agent**: LLM-based strategy generation with scanner selection and project key generation
- ✅ **Expert Agent**: RAG-based knowledge system with documentation search and best practices
- ✅ **Strategy Graph**: pydantic-graph based workflow for strategy creation
- ✅ **Analysis Tools**: Complete suite of repository analysis tools
- ✅ **Strategy Tools**: Scanner selection, validation, project key generation, SonarQube project management
- ✅ **Expert Knowledge Tools**: In-memory RAG system with documentation search, best practices, and troubleshooting
- ✅ **Knowledge Base**: Markdown-based knowledge files for best practices and scanner selection
- ✅ **Communication Infrastructure**: Agent message passing and conversation tracking
- ✅ **Parallel Processing**: Multi-repository parallel analysis with configurable workers
- ✅ **Docker Setup**: Containerization with Dockerfile

**Module Structure (Current):**
```
src/
├── models/              # Pydantic models ✅
│   ├── config.py        # AgentConfig ✅
│   ├── repository.py    # RepositoryContext, RepositoryInfo ✅
│   ├── strategy.py      # SonarQubeStrategy (full), ExpertResponse, WorkflowStructure ✅
│   └── result.py        # PreflightResult, IntegrationResult ✅
├── clients/              # API clients ✅
│   ├── base.py          # HTTP client utilities with retry ✅
│   ├── github.py         # GitHub API client (extended) ✅
│   └── sonarqube.py     # SonarQube API client (with project management) ✅
├── agents/               # Agent implementations ✅
│   ├── scanner.py       # Scanner Agent ✅
│   ├── strategist.py    # Strategist Agent ✅
│   ├── expert.py        # Expert Agent ✅
│   └── communication.py # Agent communication infrastructure ✅
├── graphs/               # Graph definitions ✅
│   ├── scanner_graph.py # Scanner workflow graph ✅
│   └── strategy_graph.py # Strategy creation graph ✅
├── tools/                # Analysis and strategy tools ✅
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
│   └── expert_knowledge.py         # Expert knowledge RAG system ✅
├── knowledge/            # Knowledge base ✅
│   ├── best_practices.md # Best practices documentation ✅
│   └── scanner_selection.md # Scanner selection guide ✅
├── utils/                # Utility functions ✅
│   └── validation.py    # PreflightChecker ✅
└── cli/                  # CLI interface ✅
    ├── main.py          # Click CLI entry point ✅
    ├── commands/         # CLI commands ✅
    │   ├── config.py     # Config command ✅
    │   ├── preflight.py  # Preflight command ✅
    │   ├── discover.py   # Discover command ✅
    │   ├── analyze.py    # Analyze command ✅
    │   ├── strategy.py   # Strategy generation command ✅
    │   └── integrate.py  # Integrate command (placeholder) ✅
    └── utils/            # CLI utilities ✅
        ├── analysis.py   # Analysis helpers ✅
        └── output.py     # Output formatting ✅
```

### Planned Implementation (Future Milestones)

**Not Yet Implemented:**
- ⏳ **Executor Agent**: Workflow file generation and PR creation
- ⏳ **Remediation Agent**: Pipeline monitoring and failure remediation
- ⏳ **Integration Graph**: Full integration workflow graph (combining Scanner → Strategist → Executor → Remediation)
- ⏳ **Workflow Generation**: CI/CD workflow file creation (YAML generation)
- ⏳ **PR Management**: Branch creation, PR opening, secret management
- ⏳ **Pipeline Monitoring**: CI/CD pipeline status tracking
- ⏳ **Advanced RAG System**: Upgrade from in-memory to vector store (FAISS/Chroma)

**Future Module Structure (Planned):**
```
src/
├── agents/              # Additional agent implementations (planned)
│   ├── executor.py      # Workflow generation and PR creation
│   └── remediation.py   # Pipeline monitoring and failure remediation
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
2. **Orchestration Layer**: Graph-based agent coordination ✅ *Partially Implemented* (Scanner Graph)
3. **Agent Layer**: Specialized AI agents ✅ *Partially Implemented* (Scanner Agent)
4. **Integration Layer**: CI/CD platform APIs, SonarQube APIs ✅ *Implemented*
5. **Analysis Layer**: Repository analysis tools ✅ *Implemented*
6. **Data Layer**: State persistence, knowledge base ⏳ *Planned*

---

## Component Design

### 1. CLI Interface ✅ *Implemented*

**Purpose**: Command-line interface for interacting with the agent.

**Responsibilities**:
- Display configuration (with masked secrets)
- Run preflight checks
- Discover repositories from GitHub organizations/users
- Analyze repositories (single or multiple)
- Execute integration workflow (placeholder for future implementation)

**Implementation**:
```12:28:src/cli/main.py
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
```

**Commands**:
- `config`: Display configuration with masked secrets ✅
- `preflight`: Run preflight checks ✅
- `discover`: Discover repositories from GitHub organization/user ✅
- `analyze`: Analyze single repository or all repositories in an organization ✅
- `strategy`: Generate SonarQube integration strategy for a repository ✅
- `integrate`: Integration workflow (placeholder) ✅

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
```5:116:src/clients/github.py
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

### 5. Repository Discovery Tools ✅ *Implemented*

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

### 6. Analysis Tools ✅ *Implemented*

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

### 6a. Strategy Tools ✅ *Implemented*

**Purpose**: Tools for strategy generation and SonarQube project management.

**Available Tools**:
- `scanner_selection.py`: Select appropriate scanner based on repository context ✅
- `scanner_validation.py`: Validate scanner choice against languages/build systems ✅
- `project_key_generation.py`: Generate SonarQube project keys ✅
- `sonarqube_project.py`: Create and manage SonarQube projects ✅
- `expert_knowledge.py`: RAG system for expert guidance (documentation search, best practices, troubleshooting) ✅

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

### 7. Orchestrator Agent ⏳ *Planned*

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

### 8. Scanner Agent (Agent 1) ✅ *Implemented*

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

### 9. Strategist Agent (Agent 2) ✅ *Implemented*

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

### 10. Executor Agent (Agent 3) ⏳ *Planned*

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

### 11. Remediation Agent (Agent 4) ⏳ *Planned*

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

### 12. Expert Agent ✅ *Implemented*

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
  ├─► Repository 1 ──► Scanner Graph ──► RepositoryContext
  │
  ├─► Repository 2 ──► Scanner Graph ──► RepositoryContext
  │
  ├─► Repository 3 ──► Scanner Graph ──► RepositoryContext
  │
  └─► Repository N ──► Scanner Graph ──► RepositoryContext
```

**Implementation**:
```39:54:src/cli/utils/analysis.py
async def analyze_multiple_repositories(
    repos: list[RepositoryInfo],
    config_obj: AgentConfig,
    output_format: str,
) -> list[RepositoryContext]:
    """Analyze multiple repositories with parallel processing."""
    semaphore = asyncio.Semaphore(config_obj.max_parallel_workers)

    async def analyze_with_semaphore(repo: RepositoryInfo) -> RepositoryContext | None:
        async with semaphore:
            return await analyze_single_repository(repo, config_obj, output_format)

    tasks = [analyze_with_semaphore(repo) for repo in repos]
    results = [r for r in await asyncio.gather(*tasks) if r is not None]
    return results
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
- **Semaphore-based throttling**: Control concurrent API calls ✅

**Current Implementation**:
```39:54:src/cli/utils/analysis.py
async def analyze_multiple_repositories(
    repos: list[RepositoryInfo],
    config_obj: AgentConfig,
    output_format: str,
) -> list[RepositoryContext]:
    """Analyze multiple repositories with parallel processing."""
    semaphore = asyncio.Semaphore(config_obj.max_parallel_workers)

    async def analyze_with_semaphore(repo: RepositoryInfo) -> RepositoryContext | None:
        async with semaphore:
            return await analyze_single_repository(repo, config_obj, output_format)

    tasks = [analyze_with_semaphore(repo) for repo in repos]
    results = [r for r in await asyncio.gather(*tasks) if r is not None]
    return results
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

**Document Version**: 1.2  
**Last Updated**: December 2024  
**Implementation Status**: Milestone 3 Complete - Strategy Planning & Expert System

