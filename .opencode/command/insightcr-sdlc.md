# InsightCR SDLC Command

## Trigger
`/insightcr-sdlc [project-description]`

## Description
Invokes the SDLC Orchestrator to run the complete software development life cycle for InsightCR.

## Execution

### Agent
- **Agent**: sdlc-orchestrator-agent
- **Role**: Coordinate complete workflow, enforce quality gates

### INPUT PROCESSING
1. **Load Seed Files**
   - Read seed/requirements.txt or seed/requirements.md
   - Read seed/business_context.md if exists
   - Read seed/existing_schema.md if exists

2. **Analyze Existing Codebase**
   - Review src/ directory structure
   - Understand existing patterns
   - Identify dependencies

### PHASE EXECUTION

#### Phase 1: Planning
- Creates: planning/project_requirements.md
- Creates: planning/project_plan.md
- Creates: planning/risk_assessment.md
- **Gate**: 5+ risks identified

#### Phase 2: Analysis
- Creates: analysis/requirements_specification.md (15+ FRs)
- Creates: analysis/use_cases.md (10+ use cases)
- Creates: analysis/domain_model.md
- Creates: analysis/data_dictionary.md
- **Gate**: 15+ functional requirements

#### Phase 3: Design
- Creates: design/architecture_document.md
- Creates: design/database_schema.md (3NF)
- Creates: design/api_specification.md
- Creates: design/component_diagrams.md
- Creates: design/sequence_diagrams.md
- **Gate**: Architecture supports all requirements

#### Phase 4: Development
- Implements: src/ code modules
- Creates: tests/unit/ unit tests
- Lints: flake8/pylint checks
- **Gate**: Code passes linting, type hints, docstrings

#### Phase 5: Testing
- Runs: pytest unit tests
- Generates: coverage reports (80%+ target)
- Creates: tests/test_plan.md
- **Gate**: 80%+ coverage, no critical bugs

#### Phase 6: Deployment
- Creates: deployment/docker/
- Creates: deployment/scripts/
- Creates: deployment/environments/
- Creates: deployment/checklist.md
- **Gate**: Deployment tested, rollback documented

#### Phase 7: Maintenance
- Creates: maintenance/operations_manual.md
- Creates: maintenance/monitoring.md
- Creates: maintenance/support_procedures.md
- Creates: maintenance/change_log.md
- **Gate**: Operations manual complete

### OUTPUT STRUCTURE
```
insightcr/
├── seed/                  # Input (provided by user)
├── planning/              # Phase 1 output
├── analysis/              # Phase 2 output
├── design/                # Phase 3 output
├── src/                   # Phase 4 output
├── tests/                 # Phase 5 output
├── deployment/            # Phase 6 output
├── maintenance/           # Phase 7 output
└── [existing files]
```

## Quality Gate Enforcement
**DO NOT proceed past any quality gate until ALL requirements are met.**

Each phase must complete with all quality gates passed before the next phase begins.

## Usage
```
/insightcr-sdlc "Add natural language query export feature"
```

## Prerequisites
- Seed files in seed/ directory (optional but recommended)
- Python 3.11+ environment
- All dependencies in requirements.txt

## NEXT STEPS
After full SDLC completes:
1. Review all generated artifacts
2. Verify quality gates passed
3. Run application: `streamlit run src/app.py`
4. Execute ETL: `python src/etl.py`
