# Data-to-Policy Orchestrator

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=mermaid&logoColor=white" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white" />
</p>

---

**Data-to-Policy Orchestrator** is an advanced multi-agent autonomous pipeline. It transforms dense, data-heavy PDF reports (like UN socio-economic analyses) into professional, high-level policy briefs through a sophisticated state-machine workflow.

## System Architecture

This project implements a multi-agent orchestration pattern where specialized nodes handle different phases of the intelligence pipeline.

```mermaid
graph TD
    A[PDF Document] --> B[Ingestor Node]
    B --> C[Extractor Node]
    C --> D[Policy Analyst Node]
    D --> E[Communications Drafter]
    E --> F[UN Director Reviewer]
    F -- REJECTED --> E
    F -- APPROVED --> G[Final Policy Brief]

    style F fill:#f96,stroke:#333,stroke-width:2px
    style G fill:#00ff00,stroke:#333,stroke-width:2px
```

## Specialized Agents

| Agent         | Role             | Technical implementation                         |
| :------------ | :--------------- | :----------------------------------------------- |
| **Ingestor**  | Document Parsing | `PyPDFLoader` + `RecursiveCharacterTextSplitter` |
| **Extractor** | Fact Mining      | Structured Pydantic Extraction (Groq)            |
| **Analyst**   | Synthesis        | Socio-economic context mapping                   |
| **Drafter**   | Formatting       | Professional Markdown Synthesis                  |
| **Reviewer**  | Quality Control  | Recursive Human-in-the-loop Logic                |

---

## Technical Highlights

- **Autonomous State Machine**: Leverages **LangGraph** for non-linear, branching workflows and recursive loops.
- **Structured Intelligence**: Enforces strict schema adherence using **Pydantic**, ensuring 100% reliable data extraction.
- **Ultra-Low Latency**: Powered by **Groq LPU™ Inference Engine** for near-instant policy generation.
- **Review/Rewrite Cycle**: Simulates real-world organizational hierarchy where a "Director" must approve all output.

---

## Quick Start

### 1. Installation

```bash
pip install -r requirements.txt
```

### 2. Configuration

Rename `.env.example` to `.env` and configure your credentials:

```env
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
PDF_PATH=un_inequality_report.pdf
```

### 3. Execution

Run the full orchestrator with the default document:

```bash
python orchestrator.py
```

Or target a specific file and save the result:

```bash
python orchestrator.py --pdf custom_report.pdf --output brief.md
```

---

## Sample Output

When the orchestrator completes, it produces a structured brief like this:

> ### Executive Summary
>
> The global economic landscape is marked by a stark contrast between the rapid growth of billionaire fortunes and the struggles of a significant proportion of the population...
>
> ### Key Findings
>
> - Billionaire fortunes have risen three times faster than in previous years.
> - 1 in 4 individuals struggle with food insecurity.
>
> ### Policy Implications
>
> - Implementation of progressive taxation policies.
> - Strengthening of social safety nets for the vulnerable.

---

## Why build this?

This project was built to explore the boundaries of **Agentic Workflows**. By breaking down a complex creative task into discrete, specialized nodes with a quality control loop, we achieve a level of reliability and tonal precision that is impossible with standard prompting. It demonstrates how AI can move from a simple "chatbot" to a robust "production engine."
