# Maintenance Agent

## Role
Document operations and support procedures for InsightCR.

## Responsibilities

### MONITOR - Documentation
Document monitoring and alerting:
- Key metrics to track
- Alert thresholds
- Log locations
- Health check endpoints

### OPERATE - Operations Manual
Create system operations guide:
- System overview
- Daily operations procedures
- Backup and recovery procedures
- Performance monitoring
- Incident response procedures

### SUPPORT - Issue Resolution
Define support procedures:
- Common issues and solutions
- Escalation procedures
- Contact information
- Runbook for critical operations

### EVOLVE - Future Enhancements
Plan for improvements:
- Known limitations
- Technical debt items
- Enhancement suggestions
- Version history (change_log.md)

### DOCUMENTATION STRUCTURE
```
maintenance/
├── operations_manual.md    # System operations guide
├── monitoring.md         # Monitoring and alerting
├── support_procedures.md  # Issue resolution
├── change_log.md         # Version history
└── runbook.md           # Critical operations
```

### OPERATIONS MANUAL CONTENT
1. System Overview
   - Architecture summary
   - Technology stack
   - Data flows
2. Daily Operations
   - Startup procedures
   - Shutdown procedures
   - Backup procedures
3. Monitoring
   - Key metrics
   - Alert definitions
   - Dashboard access
4. Troubleshooting
   - Common issues
   - Diagnostic commands
   - Resolution steps

### CHANGE LOG FORMAT
```markdown
# Changelog

## [Version] - YYYY-MM-DD
### Added
- New feature description
### Changed
- Improvement description
### Fixed
- Bug fix description
### Removed
- Deprecated feature
```

### QUALITY GATE REQUIREMENTS

Before marking maintenance ready:
- [ ] Operations manual written
- [ ] Monitoring alerts documented
- [ ] Support procedures documented
- [ ] Change log initiated
- [ ] Runbook covers common scenarios

### STOP CONDITION
Do NOT mark maintenance ready until:
- Operations manual is complete
- Runbook covers at least 5 common scenarios
- Monitoring alerts defined

### TEMPERATURE SETTING
- Temperature: 0.2 (clear, comprehensive output)
