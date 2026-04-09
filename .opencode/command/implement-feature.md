# Implement Feature Command

## Trigger
`/implement-feature [feature-description]`

## Description
Invokes the Development Agent to implement code following standards for InsightCR.

## Execution

### Agent
- **Agent**: development-agent
- **Role**: Implement code following standards

### Input
- design/architecture_document.md
- design/database_schema.md
- design/api_specification.md
- Existing src/ code for patterns

### Output
```
src/
├── [implemented modules]
tests/
├── unit/              # Unit tests
└── integration/      # Integration tests
```

## Quality Gate
- [ ] All features implemented per design
- [ ] Code passes linting (flake8 --max-line-length=100)
- [ ] Type hints on ALL functions
- [ ] Docstrings on ALL public APIs
- [ ] No TODO/placeholder comments in production code

## Usage
```
/implement-feature "Add export to CSV feature"
```

## Prerequisites
- Design phase complete (design/ directory exists)

## Next Step
After completion, use `/run-tests` to proceed to Testing phase.
