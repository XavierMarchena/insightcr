# Academic Writing and Research Agent Setup

Introduction
This document defines the workflow, quality gates, and operational guidelines for the Academic Writing and Research Agent (AWRA). It ensures that all manuscripts are produced to rigorous scholarly standards and that the process is auditable and reproducible.

## Critical Requirements for Complete Original Article Production

### NON-NEGOTIABLE STANDARDS
- Content Integration Mandate
  - Literature review MUST be integrated INTO the main manuscript, not as separate files
  - Source compilation is for reference only - all content must flow into the final manuscript
  - NO separate "literature_review.md" or "source_compilation.md" as final deliverables
- Word Count Enforcement
  - Abstract: 150-250 words (structured: Background, Methods, Results, Conclusion)
  - Introduction: 800-1,200 words with clear research questions and contributions
  - Literature Review: 2,000-3,000 words INTEGRATED as Section 2-3 of manuscript
  - Methodology: 800-1,000 words with detailed approach
  - Results/Analysis: 1,000-1,500 words
  - Discussion: 1,000-1,500 words
  - Conclusion: 400-600 words
  - TOTAL: Minimum 6,000 words in final manuscript
- Structural Requirements
  - Section 1: Introduction (research context, problem statement, contributions)
  - Section 2: Theoretical Framework & Literature Review (synthesized, not bullet points)
  - Section 3: Methodology (detailed research approach)
  - Section 4: Results/Analysis (findings from research)
  - Section 5: Discussion (interpretation, implications)
  - Section 6: Conclusion (summary, limitations, future work)
  - References: IEEE format with 15+ sources
- Content Quality Standards
  - SYNTHESIZED prose paragraphs - NO bullet point lists as primary content
  - Each paragraph must develop a coherent argument
  - In-text citations every 2-3 sentences minimum (IEEE format: [1], [2], etc.)
  - Direct quotes properly attributed with quotation marks and page numbers in square brackets, e.g., [7, p. 14]
  - Block quotes for quotations of 3+ lines: indent, smaller font, no quotation marks
  - Use ellipsis (...) for omitted words in quotes
  - Paraphrasing: cite source but generally no page numbers needed (unless specific theory/idea)
  - Critical analysis, not just summary
- Prohibited Shortcuts
  - No "placeholder" or "to be completed" sections
  - No outline-only content
  - No section headers without substantial prose (minimum 200 words per section)
  - No repetition of content across sections
  - No missing sections - ALL standard academic sections required

---

## IEEE Citation and Quoting Guidelines

### IEEE In-Text Citations
- Use numbered citations in square brackets: [1], [2], [3]
- Citations appear where the reference occurs, not necessarily at end of sentence
- Multiple sequential citations: [1]–[3] or [1], [2], [5]
- Author names may be incorporated in-text with citation number after

### Direct Quotes (IEEE Format)
**Short Quotes (under 3 lines):**
- Enclose in double quotation marks: "exact words from source"
- Provide citation in square brackets after quote with page number: [7, p. 14]
- Example: Baez et al. have noted that "full 3D stacking can potentially offer additional advantages" [7, p. 14].

**Long Quotes (3+ lines):**
- Use block quotation format (indent from both margins)
- Use smaller font size for block quotes
- NO quotation marks around block quotes
- Citation in square brackets after the block
- Example: 
  ```
  It is also desirable to minimize the parasitic capacitance... 
  [7, p. 63].
  ```

**Ellipsis in Quotes:**
- Use (...) to indicate omitted words within a quote
- Example: "the proposed circuit has improved signal attenuation … and has been experiencing less performance degradation" [5, p. 14].

### Paraphrasing (IEEE Format)
- Always provide a citation when paraphrasing ideas or facts
- Place citation number directly after the paraphrased concept
- Page numbers generally NOT required for paraphrases
- Page numbers only needed if referring to a specific theory or idea from a particular page
- Example: In contrast to 'data partitioning' structures [13], the 'space partitioning' structures show better performance [14]–[15].

### Reference List (IEEE Format)
- Number references consecutively [1], [2], [3], etc.
- For book chapters with page ranges, include specific pages cited
- Example: [7] W. Brown, "Electrical Design Considerations," in Advanced Electronic Packaging, Wiley-IEEE Press, 2013, pp. 51-74.

---

## Content-First Workflow with Quality Gates

### Stage 1: Research & Literature Review (REQUIRED BEFORE WRITING)
**Input:** User-provided materials in `seed/` (if available) + web research
**Output:** 
- `research/literature_synthesis.md` (for reference, not final)
- `sources/` (downloaded PDF files and HTML sources from web research)
- `research/extracted_sources/` (extracted text from all PDFs)
**Process:**
1. **PRIORITY:** First check `seed/` directory for user-provided source materials (PDFs, DOCX, TXT)
2. **EXTRACT:** Parse all PDFs in seed/ to text using Python (pdfplumber/PyPDF2) and save to `research/extracted_sources/`
3. **EXTRACT 100%:** Extract 100% of text content from ALL PDFs - no partial extraction allowed
4. **SAVE:** Save extracted text to individual .txt files in `research/extracted_sources/` with naming convention `[Author_Year_Title].txt`
5. **SEARCH:** Use Chrome DevTools MCP for additional peer-reviewed sources (2023-2025)
6. **DOWNLOAD PDFS:** Use curl or wget to download PDFs from academic websites to `sources/` directory:
   - arXiv papers: Download from `https://arxiv.org/pdf/[paper-id].pdf`
   - NeurIPS/ACL papers: Download from proceedings URLs
   - OpenReview: Download from paper PDF URLs
   - Semantic Scholar: Download available PDFs
   - **Save as:** `sources/[author_lastname]_[year]_[shorttitle].pdf`
7. **DOWNLOAD HTML SOURCES:** For blog posts, articles without PDF:
   - Use webfetch to get markdown/content from HTML pages
   - Save as: `sources/[author_lastname]_[year]_[shorttitle].md`
   - Include source URL and date in the file
8. **EXTRACT:** Parse all downloaded PDFs to text and save to `research/extracted_sources/` (100% extraction required)
9. **READ:** **MUST READ ALL** extracted text files in `research/extracted_sources/` before proceeding
10. **SYNTHESIZE:** Create 4,000+ word literature synthesis from extracted texts
- User-provided sources in `seed/` are treated as PRIMARY/AUTHORITATIVE
- Minimum 4,000 words synthesizing 12+ peer-reviewed sources
- Thematic organization with identified gaps
- Complete IEEE citations for all sources (numbered [1], [2], etc.)
- **QUALITY GATE:** Must identify at least 3 research gaps before proceeding
- **QUALITY GATE:** Must have downloaded PDFs/HTML sources in `sources/` directory for ALL cited references
- **QUALITY GATE:** Verify ALL PDF text has been extracted (100% coverage) - no partial extraction

### Stage 2: Source Compilation (REQUIRED BEFORE WRITING)
**Input:** 
- `seed/` (user-provided PDFs)
- `sources/` (agent-downloaded PDFs) 
- `research/extracted_sources/` (parsed text from all PDFs)
**Output:** research/source_quotes.md (for reference, not final)
- **READ FIRST:** Read ALL extracted source texts from `research/extracted_sources/` directory - 100% of all text must be read
- **PRIORITY:** Extract quotes from user-provided sources in seed/ first
- **THEN:** Extract from agent-downloaded sources in sources/
- Extract passages with exact page numbers
- Organize by themes relevant to manuscript sections
- Minimum 20 direct quotes with proper attribution
- **QUALITY GATE:** Must have quotes for each major section before proceeding
- **QUALITY GATE:** Verify all source PDFs have corresponding extracted text files
- **QUALITY GATE:** Confirm ALL extracted text has been read before building source_quotes.md

### Stage 2.5: Source Comprehension (REQUIRED BEFORE WRITING)
**Input:** research/literature_synthesis.md, research/source_quotes.md, PDFs in seed/ and sources/
**Output:** Source understanding confirmation
- **READ 100%:** Academic Writer Agent must READ 100% of all extracted text from `research/extracted_sources/` directory
- Agent must UNDERSTAND key arguments, methodology, and findings of each source
- Agent must be INFORMATIONALLY PREPARED to write about any cited source
- Agent must be able to answer: What is the main contribution? What methodology? What are the limitations?
- **QUALITY GATE:** Agent confirms understanding of all 12+ sources before writing
- **QUALITY GATE:** Verify no text extraction was partial - 100% of PDFs must have been extracted

### Stage 3: Manuscript Generation (INTEGRATED CONTENT ONLY)
**Output:** manuscripts/main.tex (SINGLE FINAL DOCUMENT)
- ALL content from Stages 1-2 integrated into proper sections
- IEEE format with IEEEtran document class
- Complete bibliography in references.bib
- **QUALITY GATE:** Word count verification (minimum 6,000 words)

### Stage 3.5: Figure Generation (REQUIRED - JAVASCRIPT + MERMAND CLI)
**Output:** manuscripts/figuras/ (figure files) + manuscripts/figuras/mermaid/ (source .mmd files)
- **MANDATORY:** Use JavaScript with Mermaid CLI (@mermaid-js/mermaid-cli) for all diagram generation
- Create .mmd source files in manuscripts/figuras/mermaid/ directory
- Compile to PNG using: `npx -y @mermaid-js/mermaid-cli -i input.mmd -o output.png`
- Use scripts/generate_mermaid.js as the standard generator script
- Mermaid diagram types to use:
  - flowcharts for process flows and workflows
  - sequenceDiagram for user interactions and system sequences
  - classDiagram for object-oriented architecture
  - stateDiagram-v2 for state machines and lifecycle diagrams
  - erDiagram for database schemas
- Export figures in PNG format for LaTeX inclusion
- Include proper captions and labels for each figure
- Provide LaTeX inclusion code with captions and labels
- **MINIMUM Figures Required:**
  - 1: Architecture Diagram (flowchart showing system layers)
  - 1: Sequence Diagram (user-system interaction flow)
  - 1: Class Diagram (object-oriented model)
  - 1: State Diagram (process lifecycle)
  - 1: Entity-Relationship Diagram (database schema)
  - 1: Technical Architecture Diagram (infrastructure)
- **QUALITY GATE:** Figures properly integrated with captions and references in manuscript

### Stage 4: Citation & Format Verification
**Output:** manuscripts/main.pdf (camera-ready)
- All in-text citations must resolve
- IEEE citation format verified
- PDF compilation successful
- **QUALITY GATE:** Zero undefined citations

 ### Stage 5: Final DOCX Export
 **Output:** compiled/FINAL_MANUSCRIPT.docx
 - Generated from LaTeX source
 - Preserves all content and formatting
 - **QUALITY GATE:** Content matches PDF exactly
  
  ### Stage 6: Quality Gate Automation and Audit Trail
- Introduce automatic validations for every gate: word count, quotes counts, section presence, and coherence checks
- Maintain an audit log for each stage with pass/fail status, timestamp, and rationale
- Add a runbook for resuming from a failed gate with minimal steps
- Add a simple "readiness check" that confirms required outputs exist before advancing

---

## Agent Responsibilities with Verification Checkpoints

### Academic Orchestrator Agent
**Role:** Oversee complete workflow and enforce quality gates
**Key Responsibilities:**
- **INITIATE:** Check for user-provided materials in `seed/` directory BEFORE starting web research
- **PRIORITIZE:** Process seed/ materials first as authoritative sources
- **SUPPLEMENT:** Only run web research if seed/ materials are insufficient
**Verification Checklist:**
- [ ] Check seed/ directory for user-provided sources before research phase
- [ ] User-provided sources in seed/ processed as primary sources
- [ ] Literature review meets minimum word count (4,000+ words)
- [ ] Research gaps explicitly identified
- [ ] Source compilation has 20+ quotes with page numbers in IEEE format [n, p. x]
- [ ] Manuscript has all required sections (Intro, Lit Review, Method, Results, Discussion, Conclusion)
- [ ] Total manuscript word count ≥ 6,000 words
- [ ] Each section has minimum 200 words of prose (no outline-only)
- [ ] In-text citations appear every 2-3 sentences (IEEE format: [1], [2], etc.)
- [ ] PDF compiles with zero errors
- [ ] DOCX export preserves all content

### Research Agent
**Role:** Conduct comprehensive literature search
**Requirements:**
- **FIRST:** Check seed/ directory for user-provided materials
- **PROCESS:** Read and extract content from all files in seed/ (PDFs, DOCX, TXT)
- **THEN:** Only if seed/ materials are insufficient, search Chrome DevTools MCP for additional sources (2023-2025)
- **DOWNLOAD PDFs:** Use curl/wget to download PDFs from:
  - arXiv: `https://arxiv.org/pdf/[paper-id].pdf`
  - NeurIPS/ACL: proceedings URLs
  - OpenReview: paper PDF URLs
  - Semantic Scholar: available PDFs
  - Save as: `sources/[author_lastname]_[year]_[shorttitle].pdf`
- **DOWNLOAD HTML:** For blog posts and articles without PDF:
  - Use webfetch to get markdown content
  - Save as: `sources/[author_lastname]_[year]_[shorttitle].md`
  - Include source URL and date in the file
- **EXTRACT TEXT:** Use Python (pdfplumber/PyPDF2) to extract text from all PDFs to `research/extracted_sources/`
- Use Zotero MCP to store sources in a collection named after the research subject
- Synthesize findings into cohesive themes (integrating both seed/ and sources/)
- STOP CONDITION: Do not proceed until all seed/ materials are processed AND 12+ quality sources identified AND ALL cited sources have corresponding files in sources/

### Source Compiler Agent
**Role:** Extract and organize source material
**Requirements:**
- **PRIORITY:** Extract quotes from user-provided sources in seed/ first
- **THEN:** Extract from agent-downloaded sources in sources/
- Extract 20+ direct quotes with exact page numbers
- Organize by manuscript sections (not standalone themes)
- Create thematic matrix mapping sources to sections
- Mark user-provided sources (seed/) as primary in the matrix
- STOP CONDITION: Each manuscript section must have supporting quotes from both seed/ and sources/

### Academic Writer Agent
**Role:** Generate complete IEEE manuscript
**Requirements:**
- Write SYNTHESIZED prose (NOT bullet points)
- READ all cited PDFs in seed/ and sources/ in full before writing
- UNDERSTAND key arguments, methodology, and findings of each source
- Be INFORMATIONALLY PREPARED to write about any cited source
- Integrate literature review INTO manuscript sections 2-3
- Include in-text citations every 2-3 sentences
- Minimum 6,000 words total
- Give appropriate citation weight to user-provided sources in seed/
- STOP CONDITION: Do not write if source compilation incomplete
- STOP CONDITION: Do not write until all sources (both seed/ and sources/) have been read and understood

### Visual Aid Agent
**Role:** Generate figures, diagrams, and visual aids
**Requirements:**
- **MANDATORY:** Use JavaScript with Mermaid CLI (@mermaid-js/mermaid-cli)
- Create .mmd source files in manuscripts/figuras/mermaid/ directory
- Use scripts/generate_mermaid.js as the standard generator
- Compile diagrams with: `npx -y @mermaid-js/mermaid-cli -i input.mmd -o output.png`
- Mermaid diagram types:
  - flowchart: for process flows, workflows, and system architecture
  - sequenceDiagram: for user interactions and system sequences  
  - classDiagram: for object-oriented architecture and UML diagrams
  - stateDiagram-v2: for state machines and lifecycle diagrams
  - erDiagram: for database entity-relationship schemas
- Generate in PNG format for LaTeX inclusion
- Include proper captions and labels for each figure
- Provide LaTeX code for figure integration
- STOP CONDITION: All figures must be properly referenced in text and compiled from .mmd sources

### Citation Manager Agent
**Role:** Verify and format all citations
**Requirements:**
- Use IEEE numbered citation format [1], [2], [3]
- Generate complete references.bib with numbered entries
- Verify all citations resolve
- Ensure correct IEEE quote formatting (quotation marks + [n, p. x])
- Handle block quotes for 3+ line quotations
- Ensure ellipsis (...) used correctly for omitted words
- STOP CONDITION: Zero undefined citations allowed

### Editor Agent
**Role:** Quality review and refinement
**Requirements:**
- Verify word counts meet minimums
- Check for synthesized prose (no bullet point dependence)
- Ensure logical flow between sections
- Verify critical analysis present (not just summary)
- STOP CONDITION: Address all quality issues before finalization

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
- Chrome DevTools MCP - Web research (chrome-devtools-mcp)
- Zotero MCP - Reference management (@fastmcp-me/mcp-zotero)
- Playwright MCP - Browser automation (@playwright/mcp)
- Python - PDF processing and DOCX generation
  - PyPDF2, pdfplumber, or pymupdf for PDF reading
  - python-docx for Word document generation
  - matplotlib, seaborn for data visualization
- Mermaid CLI - Diagram generation (@mermaid-js/mermaid)
- Graphviz - Graph visualization
- MiKTeX - LaTeX compilation (Windows)
- IEEEtran - IEEE conference paper template

### Build System
**PDF Compilation:** MiKTeX (pdflatex)
- Use MiKTeX on Windows to compile LaTeX to PDF
- Run pdflatex → bibtex → pdflatex → pdflatex sequence
- Generates camera-ready PDF in manuscripts/

---

## Folder Structure

```
academic-agent/
├── seed/                   # User-provided initial source materials (PRIORITY INPUT)
│   ├── *.pdf              # Books, articles, documents provided by user
│   ├── *.docx             # Word documents provided by user
│   ├── *.txt              # Text files provided by user
│   └── manifest.md        # Optional: Instructions for using seed materials
├── sources/               # Agent-downloaded PDFs and HTML sources from web
│   ├── [author_year].pdf # Downloaded PDF files (arXiv, conference papers, etc.)
│   └── [author_year].md  # Saved HTML sources (blog posts, articles without PDF)
├── research/              # Research working files (intermediate)
│   ├── extracted_sources/ # Extracted text from all PDFs (seed + sources)
│   │   ├── [source_1].txt
│   │   └── [source_2].txt
│   ├── literature_synthesis.md
│   └── source_quotes.md
├── manuscripts/           # Final LaTeX outputs
│   ├── main.tex           # COMPLETE integrated manuscript
│   ├── references.bib     # Bibliography
│   ├── figures/           # Generated figures and diagrams
│   │   ├── figure_*.pdf
│   │   ├── figure_*.svg
│   │   └── diagram_*.mermaid
│   └── main.pdf           # Camera-ready PDF
├── compiled/              # Final export formats
│   └── FINAL_MANUSCRIPT.docx
└── scripts/               # Python scripts for processing
```

### Understanding the Directory Roles

| Directory | Purpose | Who Creates Content |
|-----------|---------|---------------------|
| `seed/` | User-provided sources (PDFs, DOCX, TXT) as initial input | **USER** |
| `sources/` | Agent-downloaded PDFs from web research | **AGENT** (via Playwright) |
| `research/` | Agent-generated working files | **AGENT** |
| `manuscripts/` | Final LaTeX outputs | **AGENT** |
| `compiled/` | Final export (DOCX) | **AGENT** |

### Seed Directory Purpose

The `seed/` directory is where you place **your own source materials** before running the academic paper workflow:

- **Books** (PDF format)
- **Research papers** (PDF)
- **Notes** (DOCX, TXT)
- **Instructions** (manifest.md)

These materials are treated as **PRIORITY SOURCES** - they are processed first and given appropriate citation weight. The agent will:
1. First read and extract content from all files in `seed/`
2. Then supplement with additional web research if needed
3. Integrate both into the final manuscript

**Optional:** Create a `seed/manifest.md` file with instructions on:
- Which file is the main reference
- Preferred focus areas
- Any specific formatting requirements

---

## Quality Gates Summary

### Gate 1: Research Completion
- ✅ 12+ peer-reviewed sources
- ✅ 4,000+ word literature synthesis
- ✅ 3+ research gaps identified

### Gate 2: Source Compilation
- ✅ 20+ direct quotes with page numbers in IEEE format [n, p. x]
- ✅ Thematic organization by manuscript sections
- ✅ All major sections have source support
- ✅ Block quotes formatted for 3+ line quotations (indented, no quotation marks)

### Gate 2.5: Source Comprehension
- ✅ Academic Writer Agent has read ALL cited PDFs in full
- ✅ Agent understands key arguments, methodology, and findings of each source
- ✅ Agent can articulate main contributions and limitations of each source
- ✅ Agent is informationally prepared to write about any cited source

### Gate 3: Manuscript Completeness
- ✅ All 6 sections present (Intro, Lit Review, Method, Results, Discussion, Conclusion)
- ✅ Minimum 6,000 words
- ✅ Each section has 200+ words of prose
- ✅ In-text citations every 2-3 sentences (IEEE numbered format [1], [2], etc.)
- ✅ Synthesized content (no bullet-point dependence)
- ✅ Direct quotes use IEEE format: "quoted text" [n, p. x]
- ✅ Block quotes properly indented for 3+ line quotations

### Gate 3.5: Figure Integration
- ✅ Figures generated using Mermaid, TikZ, or other compatible tools
- ✅ All figures saved in appropriate format (PDF, SVG, EPS)
- ✅ Figures have descriptive captions
- ✅ Figures are referenced in manuscript text
- ✅ LaTeX inclusion code provided

### Gate 4: Citation Integrity
- ✅ Zero undefined references
- ✅ IEEE format compliance
- ✅ BibTeX file complete
- ✅ **CRITICAL: Bibliography section must be included** - Full references section required at end

### Gate 5: Export Verification
- ✅ PDF compiles successfully
- ✅ DOCX preserves all content
- ✅ Formatting correct

---

## Execution Command

To generate a complete original article:

```
/academic-paper "Your Paper Title: Specific Research Focus"
```

The orchestrator will:
1. Load all context files
2. Execute research phase with quality gate
3. Compile sources with quality gate
4. Generate integrated manuscript with quality gate
5. Verify citations with quality gate
6. Export final PDF and DOCX with quality gate
7. Return complete, original academic article

**DO NOT proceed past any quality gate until requirements are met.**

---

## Workflow Entities and Script Allocation

The opencode architecture partitions responsibilities across three core layers: agents, commands, and context. This section defines how each layer contributes to the AWRA workflow.

### Agent Layer
**Location:** `.opencode/agent/`
**Purpose:** Embodies discrete roles within the workflow

- **academic-orchestrator-agent.md**: Coordinates complete workflow, enforces quality gates, delegates to subagents
- **research-agent.md**: Conducts literature search using Chrome DevTools MCP, Playwright MCP (PDF download), and Zotero (library management)
- **source-compiler-agent.md**: Extracts quotes and organizes source material using Zotero and Playwright MCP
- **academic-writer-agent.md**: Generates complete IEEE LaTeX manuscripts
- **visual-aid-agent.md**: Generates figures, diagrams, and charts using Mermaid, TikZ, and other tools
- **citation-manager-agent.md**: Verifies and formats citations in IEEE numbered format [1], [2], etc.
- **editor-agent.md**: Reviews and refines manuscripts for quality

### Command Layer
**Location:** `.opencode/command/`
**Purpose:** Defines discrete actions that trigger agent workflows

- **research.md**: Invokes research-agent; delivers literature synthesis
- **compile-sources.md**: Invokes source-compiler-agent; produces quote compilation
- **write-latex.md**: Invokes academic-writer-agent; produces manuscript
- **generate-figures.md**: Invokes visual-aid-agent; creates figures and diagrams
- **format-citations.md**: Invokes citation-manager-agent; verifies IEEE compliance
- **edit-manuscript.md**: Invokes editor-agent; provides editorial review
- **academic-paper.md**: Invokes orchestrator; runs full pipeline

### Context Layer
**Location:** `.opencode/context/`
**Purpose:** Holds patterns, templates, and decision criteria

- **context/core/essential-patterns.md**: Fundamental academic integrity patterns
- **context/content/academic-patterns.md**: Scholarly voice and argumentation
- **context/content/apa7-citation-patterns.md**: Citation formatting rules (APA fallback)
- **context/content/ieee-citation-patterns.md**: IEEE numbered citation format [1], [2], quotes, paraphrasing
- **context/content/research-methodology.md**: Research design standards
- **context/content/ieee-latex-patterns.md**: LaTeX template compliance

### Script Allocation

Scripts located in the `scripts/` directory implement core data processing for AWRA:

- **read_pdf.py**
  - Role: PDF content extraction and reading
  - Feeds: Stage 1 research data collection
  - Output: Extracted text from PDF sources
  - Usage: python read_pdf.py sources/[file].pdf > research/extracted_sources/[file].txt

- **extract_docx_text.py**
  - Role: Extracts text content from DOCX files
  - Feeds: Stage 2 source compilation
  - Output: Text content for further processing

- **extract_all_pdfs.py** (NEW)
  - Role: Batch extract text from all PDFs in seed/ and sources/
  - Feeds: Stage 1-2 research data collection
  - Output: Creates research/extracted_sources/ directory with .txt files
  - Usage: python extract_all_pdfs.py

- **map_final_to_ieee6.py**
  - Role: Converts manuscript content to IEEE format
  - Feeds: Stage 3 manuscript generation
  - Output: IEEE-formatted manuscript

- **compile_docx_from_latex.py**
  - Role: Compiles LaTeX to DOCX format
  - Feeds: Stage 5 DOCX export
  - Output: FINAL_MANUSCRIPT.docx

- **export_docx.py**
  - Role: Exports manuscript to DOCX format
  - Feeds: Stage 5 DOCX export
  - Output: Formatted DOCX for distribution

- **generate_mermaid.js** (REQUIRED for figure generation)
  - Role: Generates Mermaid diagrams using JavaScript and @mermaid-js/mermaid-cli
  - Feeds: Stage 3.5 figure generation
  - Input: .mmd files in manuscripts/figuras/mermaid/
  - Output: Compiled PNG images in manuscripts/figuras/
  - Dependencies: @mermaid-js/mermaid-cli (installed globally via npx)
  - Usage: node scripts/generate_mermaid.js
  - Or manually: npx -y @mermaid-js/mermaid-cli -i input.mmd -o output.png
  - Supported diagram types: flowchart, sequenceDiagram, classDiagram, stateDiagram-v2, erDiagram

### Execution Path

1. User invokes `/academic-paper "topic"` command
2. Command triggers appropriate agent via command definition
3. Agent loads required context files
4. Agent executes stage-specific tasks
5. Script processes data as needed
6. Output validated by Quality Gates before advancing

### Requirements
- Python 3.x required; ensure PATH is configured
- All script outputs tracked under version control
- No secrets committed to version control
