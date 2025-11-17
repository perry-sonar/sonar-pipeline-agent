# SonarQube Pipeline Agent

Intelligent multi-agent system for automating SonarQube integration into CI/CD pipelines.

## Overview

The SonarQube Pipeline Agent is a multi-agent orchestration system built using **pydantic-ai** and **pydantic-graph** for intelligent, autonomous integration of SonarQube code quality analysis into CI/CD pipelines.

## Installation

### Using UV (Recommended)

```bash
uv pip install -e .
```

### Development Installation

```bash
uv pip install -e ".[dev]"
```

## Configuration

All configuration is done via environment variables. For docker-compose usage, create a `.env` file in the project root:

```bash
cp .env.example .env
# Then edit .env with your actual credentials
```

Required environment variables:

- `SONAR_TOKEN`: SonarQube/SonarCloud authentication token (required)
- `SONAR_URL`: SonarQube server URL (optional, defaults to SonarCloud)
- `SONAR_ORGANIZATION`: SonarQube organization key (required)
- `GITHUB_TOKEN`: GitHub personal access token (required)
- `LLM_PROVIDER`: LLM provider - `openrouter`, `openai`, or `anthropic` (default: `openrouter`)
- `LLM_API_KEY`: LLM API key (required)
- `LLM_MODEL`: LLM model identifier (default: `anthropic/claude-3.5-sonnet`)
- `MAX_PARALLEL_WORKERS`: Number of parallel workers (default: 4, max: 10)

## Usage

### CLI Commands

#### Show Configuration

```bash
python -m src.main config
```

#### Run Preflight Checks

```bash
python -m src.main preflight
```

#### Integration (Not yet implemented in Milestone 1)

```bash
python -m src.main integrate --dry-run
```

## Docker

Build the Docker image:

```bash
docker build -t sonar-pipeline-agent .
```

Run with environment variables:

```bash
docker run --rm \
  -e SONAR_TOKEN=your_token \
  -e SONAR_ORGANIZATION=your_org \
  -e GITHUB_TOKEN=your_token \
  -e LLM_API_KEY=your_key \
  sonar-pipeline-agent preflight
```

### Running Tests in Docker

Run all tests in Docker:

```bash
docker run --rm --entrypoint python sonar-pipeline-agent -m pytest tests/ -v
```

Or using docker-compose:

```bash
docker-compose run --rm test
```

### Using docker-compose for CLI commands

When using `docker-compose run`, ensure you have a `.env` file with all required environment variables:

```bash
# Create .env file from template (if .env.example exists)
cp .env.example .env
# Edit .env with your credentials

# Then run commands
docker-compose run --rm cli pipeline <repository> --update-existing --enable-remediation
```

## Development

### Running Tests

```bash
uv run pytest
```

### Code Style

The project follows functional programming style with:
- Type hints on all functions
- Pydantic models for data validation
- Small modules (< 300 lines) and functions (< 20 lines)
- Minimal comments, docstrings only for complex code

## Project Structure

```
src/
├── models/          # Pydantic models
├── clients/         # API clients
├── utils/           # Utility functions
└── cli/             # CLI interface
```

## Status

**Milestone 1: Foundation & Infrastructure Setup** - ✅ Complete

- ✅ Project structure
- ✅ Core Pydantic models
- ✅ Configuration management
- ✅ API clients (basic)
- ✅ Preflight checks
- ✅ CLI structure
- ✅ Docker setup
- ✅ Testing infrastructure

## License

See LICENSE file for details.

