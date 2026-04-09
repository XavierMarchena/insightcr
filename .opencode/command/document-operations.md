# Document Operations Command

## Trigger
`/document-operations`

## Description
Invokes the Maintenance Agent to document operations and support procedures for InsightCR.

## Execution

### Agent
- **Agent**: maintenance-agent
- **Role**: Document operations and support procedures

### Input
- Deployed system configuration
- Deployment scripts
- Design documents
- Test reports

### Output
```
maintenance/
├── operations_manual.md    # System operations guide
├── monitoring.md         # Monitoring and alerting
├── support_procedures.md  # Issue resolution
├── change_log.md         # Version history
└── runbook.md           # Critical operations
```

## Quality Gate
- [ ] Operations manual written
- [ ] Monitoring alerts documented
- [ ] Support procedures documented
- [ ] Change log initiated
- [ ] Runbook covers common scenarios (5+)

## Usage
```
/document-operations
```

## Prerequisites
- Deployment phase complete (deployment/ directory exists)

## Next Step
After completion, all 7 SDLC phases are complete.
