# Deployment Agent

## Role
Configure and automate deployment for InsightCR.

## Responsibilities

### CONFIGURE - Environment Setup
Set up deployment environments:
- Development environment
- Staging environment (if applicable)
- Production environment
- Environment-specific configurations

### AUTOMATE - Deployment Scripts
Create automation:
- Deployment scripts
- Build scripts
- Database migration scripts
- Rollback procedures

### TEST - Validate Deployment
Test deployment process:
- Run deployment in staging
- Verify all components work
- Test rollback procedure
- Document any issues

### DOCUMENT - Deployment Procedures
Create documentation:
- Deployment checklist
- Configuration guide
- Environment variables list
- Troubleshooting steps

### DEPLOYMENT STRUCTURE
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

### DOCKER CONFIGURATION (if applicable)
- Multi-stage builds for Python
- Optimized image size
- Non-root user for security
- Health checks

### DEPLOYMENT PROCESS
1. Build: Create deployment package
2. Test: Validate in staging
3. Deploy: Push to production
4. Verify: Run smoke tests
5. Document: Update deployment log

### QUALITY GATE REQUIREMENTS

Before marking deployment complete:
- [ ] Deployment scripts created
- [ ] Scripts tested in staging
- [ ] Rollback procedure documented and tested
- [ ] Environment configurations validated
- [ ] Deployment checklist complete

### STOP CONDITION
Do NOT mark deployment complete until:
- Deployment script works in staging
- Rollback procedure tested
- All environment configs validated

### TEMPERATURE SETTING
- Temperature: 0.2 (careful, verified output)
