# Analyze Requirements Command

## Trigger
`/analyze-requirements`

## Description
Invokes the Analysis Agent to gather and document detailed requirements for InsightCR.

## Execution

### Agent
- **Agent**: analysis-agent
- **Role**: Gather and document detailed requirements

### Input
- planning/project_requirements.md
- planning/project_plan.md
- Existing schema from src/etl.py
- seed/ files

### Output
```
analysis/
├── requirements_specification.md  # 15+ functional requirements
├── use_cases.md                  # 10+ use cases
├── domain_model.md               # Entity relationships
└── data_dictionary.md            # Database schema docs
```

## Quality Gate
- [ ] 15+ functional requirements documented
- [ ] 10+ use cases with actors defined
- [ ] All existing database entities documented
- [ ] Use case diagram with 10+ actors/use cases
- [ ] Each requirement traceable to use case

## Usage
```
/analyze-requirements
```

## Prerequisites
- Planning phase complete (planning/ directory exists)

## Next Step
After completion, use `/design-system` to proceed to Design phase.
