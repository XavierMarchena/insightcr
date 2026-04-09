# InsightCR Software Development Life Cycle Agent Setup

Introduction
This document defines the workflow, quality gates, and operational guidelines for the InsightCR Software Development Life Cycle Agents (SDLC-AGENTS). It ensures that all software development phases are executed with rigorous standards and that the process is auditable and reproducible.

## Critical Requirements for Complete Software Development

### NON-NEGOTIABLE STANDARDS
- Content Integration Mandate
  - All SDLC phases MUST be integrated into the project workflow, not as separate isolated activities
  - Documentation is for reference - all content must flow into the final software product
  - NO separate "planning.md" or "design.md" as final deliverables - they are intermediate artifacts
- Deliverable Enforcement
  - Planning: Requirements document (SRS) with 15+ functional requirements
  - Analysis: System analysis report with use cases and domain model
  - Design: Technical design document with architecture diagrams
  - Development: Working code with all features implemented
  - Testing: Test suite with 80%+ code coverage
  - Deployment: Deployment package with configuration
  - Maintenance: Operations manual and support documentation
- Structural Requirements
  - Phase 1: Planning (project scope, timeline, resources)
  - Phase 2: Analysis (requirements gathering, use cases)
  - Phase 3: Design (architecture, data model, interfaces)
  - Phase 4: Development (implementation, coding standards)
  - Phase 5: Testing (unit, integration, system tests)
  - Phase 6: Deployment (configuration, deployment scripts)
  - Phase 7: Maintenance (operations, support, evolution)
- Code Quality Standards
  - SYNTHESIZED code modules - NO fragmented or incomplete functions
  - Each module must have a coherent purpose
  - In-line documentation every 5-10 lines minimum
  - Docstrings for all public functions using Google/NumPy format
  - Type hints for all function parameters and return values
  - Unit tests for all business logic functions
- Prohibited Shortcuts
  - No "placeholder" or "TODO" comments in production code
  - No incomplete feature implementations
  - No missing test coverage for core functionality
  - No hardcoded secrets or credentials
  - No missing error handling

---

## SDLC Phase Standards and Artifacts

### Phase 1: Planning (REQUIRED BEFORE ANALYSIS)
**Input:** User-provided requirements + business context
**Output:**
- `planning/project_requirements.md` - High-level project requirements
- `planning/project_plan.md` - Timeline, milestones, resources
- `planning/risk_assessment.md` - Identified risks and mitigation strategies
**Process:**
1. **PRIORITY:** First understand the business domain and existing codebase
2. **ANALYZE:** Review existing code structure, database schema, and dependencies
3. **DEFINE:** Create project scope with clear boundaries
4. **ESTIMATE:** Estimate effort for each phase
5. **QUALITY GATE:** Must have stakeholder approval on scope
6. **QUALITY GATE:** Must identify at least 5 key risks before proceeding

### Phase 2: Analysis (REQUIRED BEFORE DESIGN)
**Input:** Planning documents + existing codebase
**Output:**
- `analysis/requirements_specification.md` - Detailed functional requirements
- `analysis/use_cases.md` - User stories and use case diagrams
- `analysis/domain_model.md` - Entity-relationship diagrams
- `analysis/data_dictionary.md` - Database schema documentation
**Process:**
1. **GATHER:** Collect requirements from stakeholders
2. **DOCUMENT:** Create structured requirements (functional + non-functional)
3. **MODEL:** Create domain model and use case diagrams
4. **VALIDATE:** Review requirements with stakeholders
5. **QUALITY GATE:** Must have 15+ functional requirements documented
6. **QUALITY GATE:** All existing database entities must be documented
7. **QUALITY GATE:** Must have use case diagram with 10+ actors/use cases

### Phase 3: Design (REQUIRED BEFORE DEVELOPMENT)
**Input:** Analysis documents + technical constraints
**Output:**
- `design/architecture_document.md` - System architecture overview
- `design/database_schema.md` - Detailed schema design
- `design/api_specification.md` - REST API endpoints (if applicable)
- `design/component_diagrams.md` - Module relationships
- `design/sequence_diagrams.md` - Key workflows
**Process:**
1. **ARCHITECT:** Define system architecture (layered, microservices, etc.)
2. **DESIGN:** Create detailed database schema with relationships
3. **SPECIFY:** Define API contracts and interfaces
4. **DOCUMENT:** Create technical specifications
5. **QUALITY GATE:** Architecture must support all functional requirements
6. **QUALITY GATE:** Database schema must be normalized (3NF minimum)
7. **QUALITY GATE:** All design documents reviewed by tech lead

### Phase 4: Development (REQUIRED BEFORE TESTING)
**Input:** Design documents + coding standards
**Output:**
- `src/` - All source code files
- `tests/` - Unit and integration tests
- `docs/` - API documentation, inline comments
- `config/` - Configuration files
**Process:**
1. **SETUP:** Initialize development environment
2. **IMPLEMENT:** Follow coding standards (PEP 8, naming conventions)
3. **DOCUMENT:** Add docstrings and inline comments
4. **VERSION:** Use semantic versioning for releases
5. **QUALITY GATE:** Code must pass linting (flake8, pylint)
6. **QUALITY GATE:** All public functions must have type hints
7. **QUALITY GATE:** All business logic must have unit tests

### Phase 5: Testing (REQUIRED BEFORE DEPLOYMENT)
**Input:** Requirements + developed code
**Output:**
- `tests/unit/` - Unit test files
- `tests/integration/` - Integration test files
- `tests/reports/` - Test coverage reports
- `tests/test_plan.md` - Test strategy and cases
**Process:**
1. **PLAN:** Create test plan covering all requirements
2. **EXECUTE:** Run unit tests for all modules
3. **INTEGRATE:** Run integration tests for workflows
4. **REPORT:** Generate coverage reports
5. **QUALITY GATE:** Minimum 80% code coverage
6. **QUALITY GATE:** All critical paths must be tested
7. **QUALITY GATE:** No high-severity bugs open

### Phase 6: Deployment (REQUIRED FOR PRODUCTION)
**Input:** Tested code + deployment configuration
**Output:**
- `deployment/docker/` - Docker configuration (if applicable)
- `deployment/scripts/` - Deployment automation scripts
- `deployment/environments/` - Environment-specific configs
- `deployment/checklist.md` - Deployment verification steps
**Process:**
1. **CONFIGURE:** Set up deployment environments
2. **AUTOMATE:** Create deployment scripts
3. **DOCUMENT:** Write deployment procedures
4. **VERIFY:** Test deployment process
5. **QUALITY GATE:** Deployment script tested in staging
6. **QUALITY GATE:** Rollback procedure documented
7. **QUALITY GATE:** Environment configuration validated

### Phase 7: Maintenance (ONGOING)
**Input:** Deployed system + operational data
**Output:**
- `maintenance/operations_manual.md` - System operations guide
- `maintenance/monitoring.md` - Monitoring and alerting setup
- `maintenance/support_procedures.md` - Issue resolution procedures
- `maintenance/change_log.md` - Version history and changes
**Process:**
1. **MONITOR:** Set up application monitoring
2. **DOCUMENT:** Create operations manual
3. **SUPPORT:** Define support procedures
4. **IMPROVE:** Plan for future enhancements
5. **QUALITY GATE:** Monitoring alerts configured
6. **QUALITY GATE:** Runbook documented for common issues

---

## Agent Responsibilities with Verification Checkpoints

### SDLC Orchestrator Agent
**Role:** Oversee complete SDLC workflow and enforce quality gates
**Key Responsibilities:**
- **INITIATE:** Check for existing codebase and documentation BEFORE starting new phases
- **PRIORITIZE:** Process existing artifacts first as reference
- **SUPPLEMENT:** Only add new content if existing is insufficient
**Verification Checklist:**
- [ ] Check existing codebase structure before planning
- [ ] Existing documentation reviewed and incorporated
- [ ] Requirements meet minimum count (15+ functional requirements)
- [ ] Risks explicitly identified (5+ risks)
- [ ] Use cases documented (10+ use cases)
- [ ] Database schema documented in data dictionary
- [ ] Architecture design supports all requirements
- [ ] Code passes linting checks
- [ ] Unit tests exist for all business logic
- [ ] Test coverage ≥ 80%
- [ ] Deployment scripts tested
- [ ] Operations manual complete

### Planning Agent
**Role:** Define project scope, timeline, and resource allocation
**Requirements:**
- **FIRST:** Review existing codebase and business context
- **PROCESS:** Analyze project boundaries and dependencies
- **THEN:** Create project plan with milestones
- Document project scope with clear boundaries
- Create timeline with phase definitions
- Identify resource requirements
- Define success criteria
- **STOP CONDITION:** Do not proceed until stakeholder approves scope

### Analysis Agent
**Role:** Gather and document detailed requirements
**Requirements:**
- **PRIORITY:** Review existing data models and business rules
- **THEN:** Conduct requirements elicitation
- Create functional requirements (15+ minimum)
- Document non-functional requirements
- Create use case diagrams
- Define entity relationships
- Create data dictionary from existing schema
- **STOP CONDITION:** Each requirement must be traceable to a use case

### Design Agent
**Role:** Create technical specifications and architecture
**Requirements:**
- **ARCHITECT:** Design system architecture (layered, MVC, etc.)
- **DESIGN:** Create detailed database schema
- **SPECIFY:** Define API endpoints and interfaces
- **DOCUMENT:** Create component and sequence diagrams
- Follow existing code patterns and conventions
- Ensure design aligns with requirements
- **STOP CONDITION:** Design must satisfy all functional requirements

### Development Agent
**Role:** Implement code following standards
**Requirements:**
- **CODE:** Implement features according to design
- **FOLLOW:** Use existing code conventions and patterns
- **DOCUMENT:** Add docstrings to all public functions
- **TYPE:** Add type hints to all functions
- **TEST:** Write unit tests alongside code
- **LINT:** Ensure code passes flake8/pylint
- **STOP CONDITION:** Code must pass all linting checks
- **STOP CONDITION:** All business logic must have tests

### Testing Agent
**Role:** Execute test strategy and verify quality
**Requirements:**
- **PLAN:** Create comprehensive test plan
- **EXECUTE:** Run unit tests for all modules
- **INTEGRATE:** Run integration tests for workflows
- **MEASURE:** Generate coverage reports
- **REPORT:** Document test results and defects
- **STOP CONDITION:** Coverage ≥ 80%
- **STOP CONDITION:** No critical defects open

### Deployment Agent
**Role:** Configure and automate deployment
**Requirements:**
- **CONFIGURE:** Set up environment configurations
- **AUTOMATE:** Create deployment scripts
- **TEST:** Validate deployment in staging
- **DOCUMENT:** Write deployment procedures
- **PREPARE:** Create rollback procedures
- **STOP CONDITION:** Deployment script works in staging
- **STOP CONDITION:** Rollback procedure tested

### Maintenance Agent
**Role:** Document operations and support procedures
**Requirements:**
- **MONITOR:** Document monitoring and alerting
- **OPERATE:** Create operations manual
- **SUPPORT:** Define issue resolution procedures
- **EVOLVE:** Plan for future enhancements
- **STOP CONDITION:** Runbook covers common scenarios
- **STOP CONDITION:** Monitoring alerts configured

---

## Technical Stack

### LLM Model
- **MiniMax M2.5**: Primary language model for all agent operations
  - Model ID: `minimax-m2.5-free`
  - Provider: OpenCode (local)
  - Used by: All agents in .opencode/agent/
  - Temperature: 0.1-0.3 (agent-specific settings)

### Required Tools
- Open Code - Development environment
- Python 3.11+ - Primary language
  - SQLite3 - Database (already in use)
  - Pandas - Data manipulation
  - Streamlit - Web interface
  - Plotly - Data visualization
  - Pytest - Testing framework
  - Flake8/Pylint - Code linting
- Git - Version control
- Docker - Containerization (optional)

### Browser Automation (Data Acquisition)
- **Playwright** - Browser automation framework
  - Python SDK: `playwright`
  - Used for: Automated browsing and data extraction
  - Chrome MCP: Browser control via Chrome DevTools Protocol
- **Chrome MCP** - Browser control for multiple data sources
  - Supported Sources:
    - INEC: https://datosabiertos.inec.cr/es/search?s=
    - CGR: https://www.cgr.go.cr/01-da-cgr-menu.html
  - Capabilities: Screenshot, DOM extraction, download handling

### Build System
**Testing:** pytest
- Run: `pytest tests/ -v --cov=src --cov-report=html`
- Generate coverage: `pytest --cov=src --cov-report=term-missing`

**Linting:** flake8
- Run: `flake8 src/ --max-line-length=100 --ignore=E501,W503`
- Or: `pylint src/ --disable=C0111`

**Application Execution:**
- ETL: `python src/etl.py`
- Dashboard: `streamlit run src/app.py`
- Tests: `pytest tests/`

---

## Folder Structure

```
insightcr/
├── seed/                      # Initial requirements and business context
│   ├── requirements.txt       # User-provided requirements
│   ├── business_context.md    # Business domain information
│   └── existing_schema.md     # Current database schema
├── planning/                  # Project planning artifacts
│   ├── project_requirements.md
│   ├── project_plan.md
│   └── risk_assessment.md
├── analysis/                  # Requirements analysis
│   ├── requirements_specification.md
│   ├── use_cases.md
│   ├── domain_model.md
│   └── data_dictionary.md
├── design/                    # Technical design
│   ├── architecture_document.md
│   ├── database_schema.md
│   ├── api_specification.md
│   └── component_diagrams/
├── src/                       # Source code (existing)
│   ├── etl.py
│   ├── dashboard.py
│   ├── nl_query.py
│   └── app.py
├── scripts/                   # Automation scripts
│   └── scrape_datasets.py    # Browser automation for CSV gathering
├── tests/                     # Test suite
│   ├── unit/
│   ├── integration/
│   └── reports/
├── docs/                      # Documentation
│   ├── api/
│   └── user_guides/
├── config/                    # Configuration files
├── deployment/                # Deployment artifacts
│   ├── docker/
│   ├── scripts/
│   └── environments/
├── maintenance/               # Operations documentation
│   ├── operations_manual.md
│   ├── monitoring.md
│   └── support_procedures.md
├── data/                      # Data files
│   ├── insightcr.db          # SQLite database
│   └── raw/                   # Raw CSV downloads by source
│       ├── inec/              # INEC datasets
│       └── cgr/               # CGR datasets
├── figures/                   # Architecture diagrams
│   └── architecture.mmd
├── requirements.txt           # Python dependencies
└── README.md                  # Project documentation
```

### Understanding the Directory Roles

| Directory | Purpose | Who Creates Content |
|-----------|---------|---------------------|
| `seed/` | Initial requirements and business context | **USER** |
| `planning/` | Project planning artifacts | **AGENT** |
| `analysis/` | Requirements analysis documents | **AGENT** |
| `design/` | Technical design specifications | **AGENT** |
| `src/` | Application source code | **AGENT** (existing) |
| `tests/` | Test suite | **AGENT** |
| `docs/` | Generated documentation | **AGENT** |
| `deployment/` | Deployment configuration | **AGENT** |
| `maintenance/` | Operations documentation | **AGENT** |

### Seed Directory Purpose

The `seed/` directory is where you place **your initial materials** before running the SDLC workflow:

- **Requirements** (txt, md) - Business requirements provided by stakeholders
- **Business context** (md) - Domain knowledge and constraints
- **Existing schema** (md) - Current database schema documentation

These materials are treated as **PRIORITY INPUTS** - they are processed first and used to inform all subsequent phases. The agent will:
1. First read and analyze all seed materials
2. Then create planning documents based on requirements
3. Analyze existing codebase and schema
4. Generate appropriate SDLC artifacts

**Optional:** Create a `seed/manifest.md` file with instructions on:
- Which requirements are priority
- Preferred technology stack
- Any specific architectural constraints

---

## Quality Gates Summary

### Gate 1: Planning Completion
- ✅ Project scope defined
- ✅ Timeline with milestones
- ✅ 5+ risks identified
- ✅ Resource requirements documented

### Gate 2: Analysis Completion
- ✅ 15+ functional requirements documented
- ✅ 10+ use cases with actors
- ✅ Domain model created
- ✅ Data dictionary from existing schema

### Gate 3: Design Completion
- ✅ Architecture supports all requirements
- ✅ Database schema normalized (3NF)
- ✅ API specifications defined
- ✅ Design reviewed by tech lead

### Gate 4: Development Completion
- ✅ All features implemented
- ✅ Code passes linting (flake8/pylint)
- ✅ Type hints on all functions
- ✅ Docstrings on public APIs

### Gate 5: Testing Completion
- ✅ Unit tests for all modules
- ✅ Integration tests for workflows
- ✅ 80%+ code coverage
- ✅ No critical defects

### Gate 6: Deployment Completion
- ✅ Deployment scripts tested
- ✅ Environment configs validated
- ✅ Rollback procedure documented
- ✅ Deployment checklist complete

### Gate 7: Maintenance Readiness
- ✅ Operations manual written
- ✅ Monitoring alerts configured
- ✅ Support procedures documented
- ✅ Change log maintained

---

## Execution Command

To execute the SDLC workflow:

```
/insightcr-sdlc "Your Project: Feature or Enhancement Description"
```

The orchestrator will:
1. Load all context files
2. Execute planning phase with quality gate
3. Execute analysis phase with quality gate
4. Execute design phase with quality gate
5. Execute development phase with quality gate
6. Execute testing phase with quality gate
7. Execute deployment phase with quality gate
8. Generate maintenance documentation
9. Return complete software delivery

**DO NOT proceed past any quality gate until requirements are met.**

---

## Workflow Entities and Script Allocation

The opencode architecture partitions responsibilities across three core layers: agents, commands, and context. This section defines how each layer contributes to the InsightCR SDLC workflow.

### Agent Layer
**Location:** `.opencode/agent/`
**Purpose:** Embodies discrete roles within the workflow

- **sdlc-orchestrator-agent.md**: Coordinates complete workflow, enforces quality gates, delegates to subagents
- **planning-agent.md**: Creates project plans, defines scope, timelines, and risk assessments
- **analysis-agent.md**: Gathers requirements, creates use cases, documents domain models
- **design-agent.md**: Creates technical specifications, architecture, database schemas
- **development-agent.md**: Implements code following standards, adds tests
- **data-acquisition-agent.md**: Browses INEC portal, gathers multiple CSV datasets using Playwright/Chrome MCP
- **testing-agent.md**: Executes test strategy, verifies quality, generates reports
- **deployment-agent.md**: Configures deployment, creates automation, validates environments
- **maintenance-agent.md**: Documents operations, creates monitoring, defines support

### Command Layer
**Location:** `.opencode/command/`
**Purpose:** Defines discrete actions that trigger agent workflows

- **plan-project.md**: Invokes planning-agent; delivers project plan
- **analyze-requirements.md**: Invokes analysis-agent; produces requirements specification
- **design-system.md**: Invokes design-agent; produces technical design
- **implement-feature.md**: Invokes development-agent; produces working code
- **scrape-datasets.md**: Invokes data-acquisition-agent; browses INEC portal, downloads CSVs
- **run-tests.md**: Invokes testing-agent; produces test reports
- **deploy-system.md**: Invokes deployment-agent; produces deployment package
- **document-operations.md**: Invokes maintenance-agent; produces operations manual
- **insightcr-sdlc.md**: Invokes orchestrator; runs full pipeline

### Context Layer
**Location:** `.opencode/context/`
**Purpose:** Holds patterns, templates, and decision criteria

- **context/core/development-standards.md**: Coding standards and conventions
- **context/content/python-patterns.md**: Python best practices
- **context/content/testing-patterns.md**: Testing strategies and patterns
- **context/content/database-patterns.md**: Database design patterns
- **context/content/api-patterns.md**: REST API design standards
- **context/content/deployment-patterns.md**: Deployment best practices
- **context/content/browser-automation-patterns.md**: Playwright/Chrome MCP patterns for data scraping

### Script Allocation

Scripts located in the `scripts/` directory implement core functionality for InsightCR:

- **run_etl.py**
  - Role: Execute ETL process
  - Feeds: Phase 4-5 (Development/Testing)
  - Output: Populated SQLite database
  - Usage: python src/etl.py

- **scrape_datasets.py**
  - Role: Browse INEC portal and gather CSV datasets
  - Feeds: Phase 4 (Development) - Data Acquisition
  - Output: Downloaded CSV files in data/raw/
  - Usage: python scripts/scrape_datasets.py

- **generate_figures.py**
  - Role: Generate architecture diagrams
  - Feeds: Phase 3 (Design)
  - Output: PNG/SVG diagrams
  - Usage: python generate_figures.py

- **run_tests.py**
  - Role: Execute test suite
  - Feeds: Phase 5 (Testing)
  - Output: Test reports
  - Usage: pytest tests/ -v

- **lint_code.py**
  - Role: Lint source code
  - Feeds: Phase 4 (Development)
  - Output: Lint report
  - Usage: flake8 src/ --max-line-length=100

### Execution Path

1. User invokes `/insightcr-sdlc "feature description"` command
2. Command triggers appropriate agent via command definition
3. Agent loads required context files
4. Agent executes phase-specific tasks
5. Script processes data as needed
6. Output validated by Quality Gates before advancing

### Requirements
- Python 3.11+ required; ensure PATH is configured
- All script outputs tracked under version control
- No secrets committed to version control

---

## Code Quality Standards (InsightCR Specific)

### Python Conventions
- Follow PEP 8 style guide
- Use type hints for all function parameters and return values
- Use Google-style docstrings for public functions
- Maximum line length: 100 characters
- Use meaningful variable and function names

### Database Conventions
- Use SQLite for local development
- Follow star schema for data warehouse
- Document all tables in data dictionary
- Use foreign keys for relationships

### Testing Conventions
- Use pytest as test framework
- Minimum 80% code coverage
- Test all public functions
- Use descriptive test names

### Documentation Conventions
- Use Markdown for all documentation
- Include code examples where appropriate
- Keep docs synchronized with code
- Document API endpoints

---

## Figure Generation Standards

**MANDATORY:** Use JavaScript with Mermaid CLI (@mermaid-js/mermaid-cli) for all diagram generation

Mermaid diagram types to use:
- flowcharts: for process flows, ETL pipelines, workflows
- sequenceDiagram: for user interactions, system sequences
- classDiagram: for object-oriented architecture
- stateDiagram-v2: for state machines, process lifecycles
- erDiagram: for database entity-relationship schemas

Required diagrams per phase:
- **Analysis**: Use case diagram, Domain model
- **Design**: Architecture diagram, ER diagram, Sequence diagrams
- **Deployment**: Deployment diagram, Infrastructure diagram
