# Milestone 3: Strategy Planning & Expert Agent

**Status**: Not Started  
**Priority**: P0 (Critical)  
**Estimated Effort**: 5-6 days  
**Depends On**: Milestone 2

## Overview

Implement the Strategist Agent that creates optimal SonarQube integration strategies based on repository analysis, and the Expert Agent that provides SonarQube best practices and troubleshooting guidance. This milestone enables intelligent decision-making about scanner selection, project configuration, and integration planning.

## Goals

1. Implement Strategist Agent with LLM-powered decision making
2. Implement Expert Agent with RAG-based knowledge system
3. Enable multi-agent communication between Strategist and Expert
4. Create comprehensive `SonarQubeStrategy` objects
5. Implement SonarQube project creation and binding
6. Validate scanner selection rules
7. Generate confidence scores and risk assessments

## Functional Requirements

### FR3: Integration Strategy (Agent 2: Strategist)

- **FR3.1**: Select appropriate SonarQube scanner based on repository & project characteristics
- **FR3.2**: Determine project key format
- **FR3.3**: Plan workflow structure (jobs, steps, runners)
- **FR3.4**: Identify required configuration parameters
- **FR3.5**: Assess integration risks and challenges
- **FR3.6**: Consult with Expert Agent for best practices
- **FR3.7**: Generate confidence score for strategy
- **FR3.8**: Create SonarQubeStrategy object

**Scanner Selection Rules**:
- **FR3.9**: Use `dotnet-sonarscanner` for .NET/C# projects ONLY
- **FR3.10**: Use `maven-sonarscanner` for Java Maven projects
- **FR3.11**: Use `SonarSource/sonarqube-scan-action@v6` for JavaScript/TypeScript/Node.js
- **FR3.12**: Use `sonar-scanner` CLI for other languages
- **FR3.13**: Never assume scanner type based on repository name alone

### FR6: Expert Knowledge System (Expert Agent)

- **FR6.1**: Answer questions about SonarQube features
- **FR6.2**: Provide scanner recommendations
- **FR6.3**: Explain configuration options
- **FR6.4**: Suggest best practices
- **FR6.5**: Troubleshoot errors
- **FR6.6**: Validate configurations
- **FR6.7**: Access SonarQube documentation via RAG system
- **FR6.8**: Provide source citations for answers
- **FR6.9**: Calculate confidence scores for recommendations

### FR7: Multi-Agent Communication

- **FR7.1**: Agents can send messages to other agents
- **FR7.2**: Agents can ask questions to other agents
- **FR7.3**: Agents can make requests for additional analysis
- **FR7.4**: Agents can negotiate decisions
- **FR7.5**: Prevent conversation loops (max depth tracking)
- **FR7.6**: Track conversation history
- **FR7.7**: Support asynchronous communication

## Implementation Tasks

### 1. Expert Agent Implementation

**File**: `src/agents/expert.py` (new)

Implement Expert Agent:
- `ExpertAgent`: LLM agent with SonarQube expertise
- System prompt with SonarQube knowledge
- Tools for documentation search
- Output type: `ExpertResponse`

**File**: `src/models/strategy.py` (expand)

- `ExpertResponse`: Model for expert agent responses
  - `answer: str`
  - `confidence_score: float`
  - `sources: list[str]`
  - `recommendations: list[str]`

**File**: `src/tools/expert_knowledge.py` (new)

- `search_documentation(query: str) -> list[dict]`: Simple in-memory RAG
- `validate_scanner_choice(scanner: str, context: RepositoryContext) -> bool`
- `get_best_practices(language: str, build_system: str) -> list[str]`
- `troubleshoot_error(error_message: str) -> str`

**File**: `src/knowledge/` (new directory)

- Store SonarQube documentation snippets
- Simple in-memory vector store (can be upgraded later)
- Documentation files:
  - Scanner selection guide
  - Configuration best practices
  - Common error messages and solutions
  - Platform-specific guidance

### 2. Strategist Agent Implementation

**File**: `src/agents/strategist.py` (new)

Implement Strategist Agent:
- `StrategistAgent`: LLM agent for strategy creation
- System prompt describing strategy requirements
- Tools:
  - `consult_expert_agent(question: str) -> ExpertResponse`
  - `validate_scanner_choice(scanner: str, context: RepositoryContext) -> bool`
  - `generate_project_key(repo_name: str, org_key: str) -> str`
- Output type: `SonarQubeStrategy`

**File**: `src/models/strategy.py` (expand)

Complete `SonarQubeStrategy` model:
- `scanner_type: Literal["dotnet-sonarscanner", "maven-sonarscanner", "sonarqube-scan-action", "sonar-scanner-cli"]`
- `project_key: str`
- `organization_key: str`
- `workflow_structure: WorkflowStructure`
- `configuration: dict[str, Any]`
- `confidence_score: float` (0.0 to 1.0)
- `risks: list[str]`
- `expert_consultations: list[ExpertResponse]`

**File**: `src/models/strategy.py` (expand)

- `WorkflowStructure`: Model for workflow planning
  - `jobs: list[WorkflowJob]`
  - `steps: list[WorkflowStep]`
  - `runner: str` (default: "ubuntu-latest")
  - `caching: bool`
  - `quality_gate: bool`
  - `coverage_reporting: bool`

### 3. Multi-Agent Communication

**File**: `src/agents/communication.py` (new)

- `AgentMessage`: Model for agent-to-agent messages
  - `from_agent: str`
  - `to_agent: str`
  - `message: str`
  - `context: dict[str, Any]`
  - `timestamp: datetime`

- `AgentConversation`: Track conversation history
  - `messages: list[AgentMessage]`
  - `max_depth: int`
  - `current_depth: int`

- `send_message(from_agent: Agent, to_agent: Agent, message: str) -> AgentMessage`
- `prevent_loops(conversation: AgentConversation) -> bool`

**File**: `src/tools/agent_tools.py` (new)

- `consult_expert_agent_tool`: Tool for Strategist to consult Expert
  - Takes question and context
  - Returns ExpertResponse
  - Tracks conversation depth

### 4. Scanner Selection Logic

**File**: `src/tools/scanner_selection.py` (new)

- `select_scanner(context: RepositoryContext) -> str`
- Implement strict rules:
  - .NET/C# → `dotnet-sonarscanner`
  - Java Maven → `maven-sonarscanner`
  - JavaScript/TypeScript/Node.js → `sonarqube-scan-action`
  - Others → `sonar-scanner-cli`
- Never assume based on repository name
- Validate against actual project files

**File**: `src/tools/scanner_validation.py` (new)

- `validate_scanner_choice(scanner: str, context: RepositoryContext) -> tuple[bool, str]`
- Check scanner matches detected languages/build systems
- Provide validation feedback

### 5. Project Key Generation

**File**: `src/tools/project_key_generation.py` (new)

- `generate_project_key(repo_name: str, org_key: str, structure: str) -> str`
- Format: `{org_key}_{repo_name}` for single-module
- Handle monorepo and multi-module cases
- Ensure valid SonarQube project key format

### 6. SonarQube Project Creation

**File**: `src/clients/sonarqube.py` (expand)

Add methods:
- `create_project(project_key: str, name: str, organization: str) -> bool`
- `bind_project_to_repo(project_key: str, repo_url: str) -> bool`
- `project_exists(project_key: str) -> bool`

**File**: `src/tools/sonarqube_project.py` (new)

- `ensure_project_exists(strategy: SonarQubeStrategy, repo_context: RepositoryContext) -> bool`
- Create project if it doesn't exist
- Bind to repository
- Handle errors gracefully

### 7. Strategy Graph

**File**: `src/graphs/strategy_graph.py` (new)

Create graph for strategy creation:
- `AnalyzeContext` node
- `ConsultExpert` node (optional, based on confidence)
- `SelectScanner` node
- `GenerateProjectKey` node
- `PlanWorkflow` node
- `AssessRisks` node
- `CreateStrategy` node

**File**: `src/models/repository.py` (expand)

- `StrategistState`: State for strategist workflow
  - `repository_context: RepositoryContext`
  - `strategy: SonarQubeStrategy | None`
  - `expert_consultations: list[ExpertResponse]`
  - `confidence_threshold: float = 0.7`

### 8. CLI Integration

**File**: `src/cli/main.py` (expand)

Add commands:
- `strategy <repo>`: Generate strategy for a repository
- `--consult-expert`: Force expert consultation
- `--confidence-threshold`: Set confidence threshold

## Acceptance Criteria

- ✅ Strategist Agent selects correct scanner type for each repository
- ✅ Scanner selection follows strict rules (FR3.9-FR3.13)
- ✅ Generates valid project keys
- ✅ Creates comprehensive strategy with all required fields
- ✅ Consults Expert Agent when confidence is low or explicitly requested
- ✅ Provides confidence scores and risk assessments
- ✅ Expert Agent provides accurate answers to SonarQube questions
- ✅ Expert Agent cites sources for recommendations
- ✅ Expert Agent validates configurations correctly
- ✅ Multi-agent communication works without loops
- ✅ Conversation history is tracked
- ✅ SonarQube projects are created and bound to repositories
- ✅ Strategy generation completes in < 30 seconds
- ✅ All tests pass with 80%+ code coverage

## Testing Strategy

### Unit Tests

- Test scanner selection logic with various repository contexts
- Test project key generation
- Test expert agent responses
- Test multi-agent communication
- Test conversation loop prevention

### Integration Tests

- Test full strategy generation workflow
- Test Strategist consulting Expert Agent
- Test SonarQube project creation
- Test graph execution

### Test Scenarios

- .NET project → should select `dotnet-sonarscanner`
- Java Maven project → should select `maven-sonarscanner`
- JavaScript project → should select `sonarqube-scan-action`
- Python project → should select `sonar-scanner-cli`
- Mixed-language project → should select appropriate scanner
- Monorepo → should handle multiple projects

## Dependencies

- Milestone 2 (Repository Analysis)
- pydantic-ai (for both agents)
- pydantic-graph (for strategy graph)
- SonarQube API access

## Success Metrics

- Scanner selection accuracy: 98%+ correct selections
- Strategy generation time: < 30 seconds
- Expert Agent response accuracy: 90%+ helpful responses
- Confidence scores correlate with actual success rates
- Zero conversation loops in multi-agent communication

## Out of Scope

- Advanced RAG with vector databases (future enhancement)
- Learning from past strategies (Milestone 7)
- Multi-platform strategy variations (future milestone)
- Custom quality gate creation

## Notes

- Expert Agent uses simple in-memory RAG - can be upgraded later
- Scanner selection rules are strict and must be followed
- Strategist should consult Expert when confidence is low
- Project creation should be idempotent
- Strategy should include all information needed for execution


