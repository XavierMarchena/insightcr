# Run Tests Command

## Trigger
`/run-tests`

## Description
Invokes the Testing Agent to execute test strategy and verify quality for InsightCR.

## Execution

### Agent
- **Agent**: testing-agent
- **Role**: Execute test strategy and verify quality

### Input
- analysis/requirements_specification.md
- src/ implemented code
- Test files in tests/

### Output
```
tests/
├── unit/              # Unit test results
├── integration/       # Integration test results
├── reports/          # Coverage reports
│   └── coverage/
└── test_plan.md      # Test strategy
```

## Quality Gate
- [ ] Unit tests for all modules
- [ ] Integration tests for workflows
- [ ] **80%+ code coverage** achieved
- [ ] No critical defects open
- [ ] Test plan documented

## Usage
```
/run-tests
```

## Prerequisites
- Development phase complete (src/ has implemented code)

## Commands
- Run unit tests: `pytest tests/unit/ -v`
- Run all tests: `pytest tests/ -v`
- Generate coverage: `pytest --cov=src --cov-report=html`

## Next Step
After completion, use `/deploy-system` to proceed to Deployment phase.
