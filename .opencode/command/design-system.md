# Design System Command

## Trigger
`/design-system`

## Description
Invokes the Design Agent to create technical specifications and architecture for InsightCR.

## Execution

### Agent
- **Agent**: design-agent
- **Role**: Create technical specifications and architecture

### Input
- analysis/requirements_specification.md
- analysis/use_cases.md
- analysis/domain_model.md
- analysis/data_dictionary.md
- Existing src/ code

### Output
```
design/
├── architecture_document.md    # System architecture
├── database_schema.md         # Detailed schema (3NF)
├── api_specification.md       # API endpoints
├── component_diagrams.md      # Module relationships
└── sequence_diagrams.md        # Key workflows
```

## Quality Gate
- [ ] Architecture supports ALL functional requirements
- [ ] Database schema normalized (3NF minimum)
- [ ] All design documents created
- [ ] Diagrams use Mermaid format

## Usage
```
/design-system
```

## Prerequisites
- Analysis phase complete (analysis/ directory exists)

## Next Step
After completion, use `/implement-feature` to proceed to Development phase.
