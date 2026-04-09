# Deploy System Command

## Trigger
`/deploy-system`

## Description
Invokes the Deployment Agent to configure and automate deployment for InsightCR.

## Execution

### Agent
- **Agent**: deployment-agent
- **Role**: Configure and automate deployment

### Input
- Tested code from src/
- tests/ test reports
- Design documents

### Output
```
deployment/
├── docker/              # Docker configuration
│   ├── Dockerfile
│   └── docker-compose.yml
├── scripts/            # Deployment scripts
│   ├── deploy.sh
│   ├── rollback.sh
│   └── migrate.sh
├── environments/       # Environment configs
│   ├── dev.env
│   ├── staging.env
│   └── prod.env
└── checklist.md        # Deployment verification
```

## Quality Gate
- [ ] Deployment scripts created
- [ ] Scripts tested in staging
- [ ] Rollback procedure documented
- [ ] Environment configurations validated
- [ ] Deployment checklist complete

## Usage
```
/deploy-system
```

## Prerequisites
- Testing phase complete (80%+ coverage achieved)

## Next Step
After completion, use `/document-operations` to proceed to Maintenance phase.
