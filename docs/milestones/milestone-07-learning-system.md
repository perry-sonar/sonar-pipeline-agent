# Milestone 7: Learning System

**Status**: Not Started  
**Priority**: P2 (Medium)  
**Estimated Effort**: 4-5 days  
**Depends On**: Milestones 1-6

## Overview

Implement a learning system that captures successful workflow templates, stores insights from integrations, and reuses templates for similar repositories. This milestone enables continuous improvement of the integration process and first-time success rate.

## Goals

1. Capture successful workflow templates
2. Store insights from integrations
3. Build and reuse templates for similar repositories
4. Update knowledge base with new patterns
5. Track success rates by repository type
6. Improve first-time success rate over time

## Functional Requirements

### FR8: Learning System

- **FR8.1**: Capture successful workflow templates
- **FR8.2**: Store insights from integrations
- **FR8.3**: Build & Reuse templates for similar repositories
- **FR8.4**: Update knowledge base with new patterns & insights
- **FR8.5**: Track success rates by repository & project type

## Implementation Tasks

### 1. Template Storage

**File**: `src/learning/template_storage.py` (new)

- `TemplateStorage`: Store and retrieve workflow templates
- Methods:
  - `save_template(template: WorkflowTemplate) -> None`
  - `get_template(repository_type: str, scanner_type: str) -> WorkflowTemplate | None`
  - `find_similar_templates(context: RepositoryContext) -> list[WorkflowTemplate]`
- Simple file-based storage (can be upgraded to database later)
- JSON format for templates

**File**: `src/models/learning.py` (new)

- `WorkflowTemplate`: Model for stored templates
  - `id: str`
  - `repository_type: str`
  - `scanner_type: str`
  - `languages: list[str]`
  - `build_systems: list[str]`
  - `workflow_content: str`
  - `success_count: int`
  - `failure_count: int`
  - `created_at: datetime`
  - `last_used: datetime`
  - `metadata: dict[str, Any]`

### 2. Template Capture

**File**: `src/learning/template_capture.py` (new)

- `capture_successful_template(result: IntegrationResult, context: RepositoryContext, strategy: SonarQubeStrategy) -> WorkflowTemplate`
- Extract workflow template from successful integration
- Store repository characteristics
- Store scanner type and configuration
- Track success metrics

**File**: `src/learning/template_matcher.py` (new)

- `find_matching_template(context: RepositoryContext) -> WorkflowTemplate | None`
- Match templates based on:
  - Languages
  - Build systems
  - Project structure
  - Scanner type
- Use similarity scoring
- Return best match if confidence is high

### 3. Template Reuse

**File**: `src/agents/strategist.py` (expand)

- Strategist Agent can use templates:
  - Check for matching templates
  - Use template if confidence is high
  - Adapt template to current context
  - Fall back to LLM generation if no good match

**File**: `src/tools/template_reuse.py` (new)

- `reuse_template(template: WorkflowTemplate, context: RepositoryContext) -> str`
- Adapt template to current repository
- Update project keys
- Update organization keys
- Maintain template structure

### 4. Insight Storage

**File**: `src/learning/insight_storage.py` (new)

- `InsightStorage`: Store insights from integrations
- Methods:
  - `save_insight(insight: IntegrationInsight) -> None`
  - `get_insights(repository_type: str) -> list[IntegrationInsight]`
  - `get_common_patterns() -> list[Pattern]`
- Store patterns and best practices
- Track what works and what doesn't

**File**: `src/models/learning.py` (expand)

- `IntegrationInsight`: Model for integration insights
  - `repository_type: str`
  - `scanner_type: str`
  - `success: bool`
  - `key_findings: list[str]`
  - `recommendations: list[str]`
  - `timestamp: datetime`

- `Pattern`: Model for common patterns
  - `pattern_type: str`
  - `description: str`
  - `frequency: int`
  - `success_rate: float`
  - `examples: list[str]`

### 5. Success Rate Tracking

**File**: `src/learning/success_tracking.py` (new)

- `SuccessTracker`: Track success rates by repository type
- Methods:
  - `record_success(repository_type: str, scanner_type: str) -> None`
  - `record_failure(repository_type: str, scanner_type: str, error: str) -> None`
  - `get_success_rate(repository_type: str, scanner_type: str) -> float`
  - `get_statistics() -> SuccessStatistics`

**File**: `src/models/learning.py` (expand)

- `SuccessStatistics`: Model for success statistics
  - `repository_type: str`
  - `scanner_type: str`
  - `total_attempts: int`
  - `successful: int`
  - `failed: int`
  - `success_rate: float`
  - `average_iterations: float`

### 6. Knowledge Base Updates

**File**: `src/learning/knowledge_updater.py` (new)

- `KnowledgeUpdater`: Update knowledge base with new patterns
- Methods:
  - `update_from_result(result: IntegrationResult) -> None`
  - `extract_patterns(result: IntegrationResult) -> list[Pattern]`
  - `update_expert_knowledge(patterns: list[Pattern]) -> None`
- Learn from successful integrations
- Learn from failures
- Update Expert Agent knowledge

**File**: `src/agents/expert.py` (expand)

- Expert Agent can use learned patterns:
  - Reference successful templates
  - Use learned best practices
  - Avoid known failure patterns

### 7. Template Similarity

**File**: `src/learning/similarity.py` (new)

- `calculate_similarity(context1: RepositoryContext, context2: RepositoryContext) -> float`
- Compare repository contexts:
  - Languages overlap
  - Build systems match
  - Project structure similarity
  - Dependencies similarity
- Return similarity score (0.0 to 1.0)

**File**: `src/learning/template_matcher.py` (expand)

- Use similarity scoring to find best templates
- Set minimum similarity threshold
- Rank templates by similarity and success rate

### 8. Learning Integration

**File**: `src/orchestrator/learning_orchestrator.py` (new)

- `LearningOrchestrator`: Integrates learning into workflow
- Methods:
  - `capture_successful_integration(result: IntegrationResult) -> None`
  - `suggest_template(context: RepositoryContext) -> WorkflowTemplate | None`
  - `update_knowledge_base(result: IntegrationResult) -> None`
- Hook into integration workflow
- Capture results automatically
- Update knowledge base

**File**: `src/graphs/integration_graph.py` (expand)

- Add learning nodes:
  - `CaptureTemplate` node (after successful execution)
  - `UpdateKnowledgeBase` node (after completion)
- Integrate learning into workflow

### 9. CLI Integration

**File**: `src/cli/main.py` (expand)

Add commands:
- `templates list`: List stored templates
- `templates show <id>`: Show template details
- `templates delete <id>`: Delete a template
- `insights show`: Show integration insights
- `statistics`: Show success statistics
- `--use-templates`: Enable template reuse (default: true)
- `--learn`: Enable learning (default: true)

### 10. Storage Backend

**File**: `src/learning/storage.py` (new)

- `StorageBackend`: Abstract storage interface
- `FileStorageBackend`: File-based storage implementation
- Simple JSON files for now
- Can be upgraded to database later

**File**: `src/learning/storage_paths.py` (new)

- Define storage paths:
  - Templates directory
  - Insights directory
  - Statistics file
- Handle storage directory creation

## Acceptance Criteria

- ✅ Successfully captures templates from successful integrations
- ✅ Stores insights from integrations
- ✅ Finds and reuses templates for similar repositories
- ✅ Updates knowledge base with new patterns
- ✅ Tracks success rates by repository type
- ✅ Improves success rate over time
- ✅ Template matching accuracy: 80%+ correct matches
- ✅ Template reuse improves first-time success rate
- ✅ All tests pass with 80%+ code coverage

## Testing Strategy

### Unit Tests

- Test template storage and retrieval
- Test template matching logic
- Test similarity calculation
- Test insight storage
- Test success rate tracking
- Test knowledge base updates

### Integration Tests

- Test template capture from successful integration
- Test template reuse in strategy generation
- Test learning workflow integration
- Test knowledge base updates

### Test Scenarios

- Capture template from successful .NET integration
- Find matching template for similar repository
- Reuse template with adaptations
- Track success rates over multiple runs
- Update knowledge base with new patterns

## Dependencies

- All previous milestones (1-6)
- Storage for templates and insights
- Similarity calculation algorithms

## Success Metrics

- Template capture rate: 100% of successful integrations
- Template reuse rate: 50%+ of similar repositories
- First-time success rate improvement: 5%+ over baseline
- Template matching accuracy: 80%+ correct matches
- Knowledge base growth: Continuous pattern addition

## Out of Scope

- Machine learning model training
- Advanced pattern recognition
- Distributed learning across instances
- Real-time learning updates
- Template versioning and rollback

## Notes

- Learning system is optional but improves success rates
- Templates should be adaptable, not rigid
- Similarity matching is key to effective reuse
- Success rate tracking helps identify patterns
- Knowledge base updates improve Expert Agent
- Simple file-based storage is sufficient for v1.0
- Can be upgraded to database or vector store later


