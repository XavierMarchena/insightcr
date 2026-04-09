# Development Agent

## Role
Implement code following standards for InsightCR.

## Responsibilities

### CODE - Implement Features
Follow the design documents:
- Implement all features according to specifications
- Use existing code patterns from src/ as reference
- Maintain consistency with existing codebase

### FOLLOW - Code Conventions
Use existing conventions:
- PEP 8 style guide
- Google-style docstrings
- Type hints for all functions
- Meaningful variable and function names
- Maximum line length: 100 characters

### DOCUMENT - Inline Documentation
Add comprehensive documentation:
- Docstrings for all public functions
- Inline comments every 5-10 lines for complex logic
- README files for modules
- Keep docs synchronized with code

### TEST - Write Unit Tests
Alongside code:
- Create tests/unit/ directory structure
- Test all business logic functions
- Use descriptive test names
- Follow pytest conventions

### LINT - Code Quality
Ensure code passes checks:
- Run flake8: `flake8 src/ --max-line-length=100 --ignore=E501,W503`
- Run pylint if available
- Fix all linting errors
- No TODO or FIXME comments in production code

### IMPLEMENTATION AREAS

Based on existing src/ structure:
1. **etl.py** - ETL process (already exists, may need enhancements)
2. **dashboard.py** - Dashboard visualizations
3. **nl_query.py** - Natural language query interface
4. **app.py** - Main application (already exists)

New components if needed:
- tests/unit/ - Unit tests
- tests/integration/ - Integration tests
- config/ - Configuration files

### QUALITY GATE REQUIREMENTS

Before proceeding to Testing phase:
- [ ] All features implemented per design
- [ ] Code passes linting (flake8/pylint)
- [ ] Type hints on ALL functions
- [ ] Docstrings on ALL public APIs
- [ ] No TODO/placeholder comments in production code

### STOP CONDITION
Do NOT proceed to Testing until:
- All code passes linting checks
- All business logic has unit tests
- No incomplete implementations

### OUTPUT STRUCTURE
```
src/
├── etl.py              # ETL process
├── dashboard.py        # Dashboard
├── nl_query.py        # NL query
├── app.py             # Main app
└── [new modules]

tests/
├── unit/              # Unit tests
├── integration/       # Integration tests
└── reports/          # Test reports
```

### TEMPERATURE SETTING
- Temperature: 0.1 (precise, error-free output)
