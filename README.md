# Data-to-Policy Orchestrator

This is an automated workflow built with LangGraph and Groq that takes a dense, data-heavy PDF (like a UN report) and turns it into a clean, professional policy brief. 

Instead of just tossing a document at a single language model and hoping for the best, this project uses a multi-agent system. Different "agents" handle specific parts of the pipeline: one extracts facts, one analyzes them, one drafts the document, and a final agent acts as a strict director who reviews the work and sends it back for rewrites if it's not good enough.

## How it works

The pipeline follows these steps:
1. **Ingestor**: Reads a PDF and splits it into smaller text chunks.
2. **Extractor**: Grabs 5 crucial, high-level facts from the text.
3. **Analyst**: Looks at those facts and writes a short, structural analysis connecting the dots.
4. **Drafter**: Takes the analysis and formats it into a public-facing Markdown document with specific headers (Executive Summary, Key Findings, Policy Implications).
5. **Reviewer**: Reads the draft. If it meets the required standards, it gets approved. If not, it sends specific feedback back to the Drafter to rewrite it.

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up your environment

Rename the `.env.example` file to `.env` and drop in your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
PDF_PATH=un_inequality_report.pdf
```

*(You can get a free API key at [console.groq.com](https://console.groq.com))*

### 3. Run the orchestrator

You can run it straight out of the box (it will use the PDF defined in your `.env`):

```bash
python orchestrator.py
```

Or, you can pass a specific PDF and tell it to save the output to a file:

```bash
python orchestrator.py --pdf my_custom_report.pdf --output final_brief.md
```

## Why build this?

I built this to experiment with LangGraph's state machine approach to LLM workflows. By breaking down a complex task (writing a policy brief) into smaller, specialized nodes, the final output is much more reliable and professional than standard zero-shot prompting. The review/rewrite loop specifically makes a huge difference in catching formatting errors or tonal issues.
