# Plan Project Command

## Trigger
`/plan-project`

## Description
Invokes the Planning Agent to create project planning artifacts for InsightCR.

## Execution

### Agent
- **Agent**: planning-agent
- **Role**: Define project scope, timeline, and resource allocation

### Input
- seed/requirements.txt or seed/requirements.md
- seed/business_context.md (if exists)
- seed/existing_schema.md (if exists)
- Existing src/ code structure

### Output
```
planning/
├── project_requirements.md    # High-level requirements
├── project_plan.md           # Timeline and milestones
└── risk_assessment.md       # Risk analysis (5+ risks)
```

## Quality Gate
- [ ] 5+ risks identified with mitigation strategies
- [ ] Project scope defined with clear boundaries
- [ ] Timeline with phase definitions exists
- [ ] Resource requirements documented
- [ ] All seed files reviewed

## Usage
```
/plan-project "New feature description"
```

## Next Step
After completion, use `/analyze-requirements` to proceed to Analysis phase.
