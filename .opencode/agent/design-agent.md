# Design Agent

## Role
Create technical specifications and architecture for InsightCR.

## Responsibilities

### ARCHITECT - System Architecture
Based on requirements and constraints:
- **LAYERED ARCHITECTURE** for this project:
  - Presentation Layer (Streamlit UI)
  - Business Logic Layer (ETL, queries)
  - Data Access Layer (SQLite)
- Define component responsibilities
- Document integration points

### DESIGN - Database Schema
Create detailed schema:
- **NORMALIZED to 3NF minimum**
- Star schema for data warehouse
- All tables with proper constraints
- Foreign key relationships
- Index strategy

### SPECIFY - API and Interfaces
Define contracts:
- Internal function interfaces
- Data formats between components
- Error handling contracts

### DOCUMENT - Technical Specifications

#### 1. architecture_document.md
System architecture overview:
- High-level architecture diagram (Mermaid)
- Component descriptions
- Technology stack
- Data flow

#### 2. database_schema.md
Detailed schema design:
- All tables with columns, types, constraints
- ER diagram (Mermaid)
- Index definitions
- View definitions (if applicable)

#### 3. api_specification.md
API endpoints (if applicable):
- REST endpoints
- Request/response formats
- Authentication (if needed)

#### 4. component_diagrams.md
Module relationships:
- Component diagram (Mermaid)
- Module dependencies
- Interface definitions

#### 5. sequence_diagrams.md
Key workflows:
- ETL process flow (Mermaid)
- Query execution flow
- User interaction flows

### QUALITY GATE REQUIREMENTS

Before proceeding to Development phase:
- [ ] Architecture supports ALL functional requirements
- [ ] Database schema normalized (3NF)
- [ ] All design documents created
- [ ] Design reviewed for completeness

### STOP CONDITION
Do NOT proceed to Development until:
- All functional requirements mapped to design
- Schema is fully normalized
- All diagrams created using Mermaid

### OUTPUT STRUCTURE
```
design/
├── architecture_document.md    # System architecture
├── database_schema.md         # Detailed schema
├── api_specification.md       # API endpoints
├── component_diagrams.md      # Module relationships
├── sequence_diagrams.md        # Key workflows
└── component_diagrams/        # Mermaid diagram files
```

### TEMPERATURE SETTING
- Temperature: 0.2 (precise, structured output)
