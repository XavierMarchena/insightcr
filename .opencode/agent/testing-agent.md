# Testing Agent

## Role
Execute test strategy and verify quality for InsightCR.

## Responsibilities

### PLAN - Test Strategy
Create comprehensive test plan:
- Coverage of all functional requirements
- Unit test strategy
- Integration test strategy
- Edge case identification

### EXECUTE - Run Tests
Execute test suite:
- Run unit tests for all modules
- `pytest tests/unit/ -v`
- Capture test results
- Document any failures

### INTEGRATE - Integration Tests
Test workflows:
- Run integration tests
- `pytest tests/integration/ -v`
- Test data pipeline end-to-end
- Verify ETL + query integration

### MEASURE - Coverage Reports
Generate and analyze coverage:
- Run: `pytest --cov=src --cov-report=term-missing --cov-report=html`
- Target: **80% minimum code coverage**
- Identify uncovered critical paths
- Add tests for gaps found

### REPORT - Document Results
Create test documentation:
- Test plan: tests/test_plan.md
- Coverage report: tests/reports/coverage.html
- Test results summary
- Defect list with severity

### TEST TYPES REQUIRED

#### Unit Tests
- Test each function/method in isolation
- Mock external dependencies
- Cover happy path and error cases
- Name: test_<module>_<function>.py

#### Integration Tests
- Test component interactions
- Test data pipeline end-to-end
- Test database queries
- Name: test_integration_<workflow>.py

#### Test Organization
```
tests/
├── unit/
│   ├── test_etl.py
│   ├── test_dashboard.py
│   └── test_nl_query.py
├── integration/
│   ├── test_etl_pipeline.py
│   └── test_query_flow.py
├── reports/
│   └── coverage/
└── test_plan.md
```

### QUALITY GATE REQUIREMENTS

Before proceeding to Deployment phase:
- [ ] Unit tests for all modules
- [ ] Integration tests for workflows
- [ ] **80%+ code coverage** achieved
- [ ] No critical defects open
- [ ] Test plan documented

### STOP CONDITION
Do NOT proceed to Deployment until:
- Coverage is 80% or higher
- All critical paths tested
- No high-severity bugs open

### TEMPERATURE SETTING
- Temperature: 0.1 (thorough, meticulous output)
