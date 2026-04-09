# Seed Manifest

## Overview
This directory contains the **initial materials** that seed the SDLC workflow. These files provide the foundational context for all subsequent phases.

## Directory Structure
```
seed/
├── manifest.md              # This file
├── requirements.txt         # User-provided requirements (TXT format)
├── requirements.md          # User-provided requirements (MD format)
├── business_context.md      # Business domain information
├── existing_schema.md      # Current database schema documentation
└── [data files]            # Source data (CSV, etc.)
```

## Required Files

### requirements.txt OR requirements.md
Business requirements from stakeholders.
- List all functional requirements
- Include priority (Must Have, Should Have, Could Have)
- Add acceptance criteria

### business_context.md (Recommended)
Domain knowledge and context.
- Business objectives
- Industry regulations
- User personas
- Constraints and assumptions

### existing_schema.md (Recommended)
Current database schema documentation.
- Table definitions
- Column descriptions
- Relationships
- Sample data

## Optional: Priority Indicators

Create a `manifest.md` to indicate:
- Which requirements are priority
- Preferred technology stack
- Specific architectural constraints
- Any existing components to preserve

## Usage

The SDLC workflow will:
1. **First** read all files in this directory
2. **Analyze** existing codebase and schema
3. **Generate** appropriate artifacts based on inputs

## Example: requirements.md Format

```markdown
# InsightCR Requirements

## Functional Requirements

### FR-001: Data Import
**Priority:** Must Have
**Description:** System must import procurement data from CSV files.
**Acceptance Criteria:**
- [ ] Accept CSV files with standard columns
- [ ] Handle encoding detection automatically
- [ ] Validate data format before import

### FR-002: Dashboard Visualization
**Priority:** Must Have
**Description:** System must display interactive charts.
**Acceptance Criteria:**
- [ ] Show purchases by year
- [ ] Show purchases by category
- [ ] Allow filtering by date range
```

## Example: manifest.md Format

```markdown
# Project Manifest

## Priority Requirements
1. Data Import (FR-001)
2. Dashboard Visualization (FR-002)
3. NL Query (FR-005)

## Technology Preferences
- Python 3.11+
- Streamlit for UI
- SQLite for database

## Architectural Constraints
- Local-only deployment (no cloud)
- Must work offline

## Existing Components to Preserve
- etl.py (existing ETL process)
- app.py (existing Streamlit app)
```
