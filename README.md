#  Data-to-Policy Orchestrator

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=mermaid&logoColor=white" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white" />
</p>

---

<p align="center">
  <img src="demo/dpo_poster.png" alt="Data-to-Policy Orchestrator Poster" width="100%" />
</p>

---

## 🌟 Overview

### The Challenge
Imagine you are handed a **100-page socio-economic report** packed with complex data, dense tables, and academic language. You need to extract the most critical facts and turn them into a clear, high-level summary that a policymaker can read and understand in just 5 minutes. Normally, this task takes days of research, writing, and editorial review.

### The Solution
The **Data-to-Policy Orchestrator** is an intelligent AI-powered pipeline that completes this entire workflow **in seconds**. 

Rather than relying on a single AI chatbot (which might overlook facts or make formatting mistakes), this system simulates a **collaborative team of specialized AI Agents**. They split the workload, draft the brief, review it against strict rules, and recursively rewrite it until it meets the standards of a UN Policy Director.

---

### 🤝 The "Office" Analogy: How It Works

Think of this orchestrator as an automated, highly efficient policy research department:

1. **The Ingestor 📂** (Document Loader): Scans the raw PDF report, cleans the formatting, and breaks it down into small, readable sections.
2. **The Extractor 🕵️‍♂️** (Fact Miner): Acts as the researcher, mining the sections to find the 5 most critical statistical facts.
3. **The Analyst 🧠** (Context Mapper): Connects the dots. It explains *why* those statistics matter and maps their broader socio-economic causes.
4. **The Drafter ✍️** (Writer): Formats the analysis into a polished, executive-ready document in professional Markdown format.
5. **The Reviewer 👑** (UN Director): Inspects the final brief. If it doesn't meet professional standards, the Director rejects it, writes feedback, and sends it back to the Drafter to fix. If it is perfect, it is approved and published.

---

## 📐 System Architecture

The workflow is modeled as a state machine using **LangGraph**. This guarantees that the AI agents follow a strict order of operations and execute the quality feedback loop seamlessly.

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

---

## 👥 Specialized Agents Directory

| Agent / Node | Human Role | Core Technical Stack | Responsibility |
| :--- | :--- | :--- | :--- |
| **Ingestor** | Document Ingestion | `PyPDFLoader` + `RecursiveCharacterTextSplitter` | Parses PDF files and chunks them into semantic pieces. |
| **Extractor** | Fact Miner | Structured Pydantic Extraction (Groq) | Uses a strict JSON schema to guarantee exactly 5 clean, statistics-based facts. |
| **Analyst** | Context Analyst | Groq LLM Synthesis | Translates dry statistics into high-level socio-economic context. |
| **Drafter** | Professional Writer | Markdown Formatter | Structures the synthesized analysis into standard UN briefing sections. |
| **Reviewer** | Quality Director | Critique & Feedback Loop | Inspects headings, tone, and requirements. Automatically loops back on rejection. |

---

## ⚡ Technical Highlights

* **Autonomous State Machine**: Built on **LangGraph** to allow complex, non-linear logic (like review-and-rewrite loops) that traditional AI chains cannot handle.
* **Structured Data Extraction**: Enforces strict validation using **Pydantic** schemas, eliminating LLM formatting errors and hallucinations.
* **Ultra-Low Latency**: Powered by the **Groq LPU™ Inference Engine** (utilizing Llama-3.3-70b-versatile) for near-instantaneous multi-agent iteration.
* **Review/Rewrite Cycle**: Mimics human organizational hierarchy, ensuring high-quality, professional-grade outputs every time.

---

## Quick Start 

### 1. Installation
Clone the repository and install the required dependencies:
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
Run the full orchestrator using the default document:
```bash
python orchestrator.py
```

To run with a custom PDF and custom output path:
```bash
python orchestrator.py --pdf custom_report.pdf --output brief.md
```

---

## 📝 Sample Output Preview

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

## 💡 Why Build This? (The Power of Agentic Design)

Most conversational AI experiences are **single-shot**: you send a prompt, and you get an answer. However, for high-stakes professional documents, single-shot generation is insufficient. Humans write in drafts, solicit feedback, and revise. 

This project explores the power of **Agentic Workflows**. By modeling collaboration as a state machine, the system achieves a level of tonal precision and factual reliability that single-shot prompts simply cannot match. It demonstrates how AI can transition from a simple interactive "chatbot" to a robust, autonomous "production engine."
