import os
import logging
import argparse
from typing import TypedDict, List, Optional
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

# --- Configuration & Logging ---
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# --- State Definition ---

class GraphState(TypedDict):
    """
    Represents the state of our orchestration graph.
    """
    raw_chunks: List[str]
    facts: List[str]
    analysis: Optional[str]
    draft: Optional[str]
    feedback: Optional[str]
    is_approved: bool
    pdf_path: Optional[str]

# --- Data Schemas ---

class FactList(BaseModel):
    """Schema for structured fact extraction."""
    facts: List[str] = Field(
        description="A list of 5 key statistical facts or structural bottlenecks regarding inequality."
    )

class ReviewResult(BaseModel):
    """Schema for the UN Director's review."""
    is_approved: bool = Field(description="True if the brief is perfect. False if it needs revisions.")
    feedback: str = Field(description="If False, explain exactly what needs to be fixed. If True, leave blank.")

# --- Nodes ---

def ingest_document(state: GraphState) -> GraphState:
    """Loads a PDF document and splits it into manageable text chunks."""
    logger.info("--- NODE: INGESTING & CHUNKING PDF ---")
    
    pdf_path = state.get("pdf_path") or os.getenv("PDF_PATH", "un_inequality_report.pdf")
    if not os.path.exists(pdf_path):
        logger.error(f"File not found: {pdf_path}")
        raise FileNotFoundError(f"Could not find the document at {pdf_path}")

    try:
        loader = PyPDFLoader(pdf_path)
        docs = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
        split_docs = text_splitter.split_documents(docs)
        chunks = [doc.page_content for doc in split_docs]
        
        logger.info(f"Successfully split document into {len(chunks)} chunks.")
        return {**state, "raw_chunks": chunks}
    except Exception as e:
        logger.error(f"Failed to ingest document: {e}")
        raise

def extract_facts(state: GraphState) -> GraphState:
    """Analyzes document chunks to extract key facts using Groq LLM."""
    logger.info("--- NODE: EXTRACTING FACTS (GROQ) ---")
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Missing valid GROQ_API_KEY")

    chunks = state.get("raw_chunks", [])[:10]
    if not chunks:
        logger.error("No chunks found in state.")
        return state

    text_to_analyze = "\n\n".join(chunks)
    
    try:
        model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        llm = ChatGroq(model_name=model_name, temperature=0, groq_api_key=api_key)
        structured_llm = llm.with_structured_output(FactList)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert socio-economic researcher. Extract exactly 5 crucial statistical facts from the text."),
            ("human", "Here is the text:\n\n{text}")
        ])
        
        extractor_chain = prompt | structured_llm
        result = extractor_chain.invoke({"text": text_to_analyze})
        
        return {**state, "facts": result.facts}
    except Exception as e:
        logger.error(f"Error during fact extraction: {e}")
        raise

def analyze_structure(state: GraphState) -> GraphState:
    """Synthesizes extracted facts into a structural socio-economic analysis."""
    logger.info("--- NODE: ANALYZING STRUCTURAL CAUSES ---")
    
    facts = state.get("facts", [])
    facts_text = "\n".join([f"- {fact}" for fact in facts])
    
    try:
        model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        llm = ChatGroq(model_name=model_name, temperature=0.2)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a Senior Policy Analyst for the United Nations. Write a professional 2-3 paragraph analytical synthesis."),
            ("human", "Analyze these facts:\n\n{facts_text}")
        ])
        
        analyst_chain = prompt | llm
        result = analyst_chain.invoke({"facts_text": facts_text})
        
        return {**state, "analysis": result.content}
    except Exception as e:
        logger.error(f"Error during analysis: {e}")
        raise

def draft_brief(state: GraphState) -> GraphState:
    """The Communications Lead formats the analysis into a Markdown brief."""
    logger.info("--- NODE: DRAFTING THE BRIEF ---")
    
    analysis = state["analysis"]
    feedback = state.get("feedback", "")
    
    try:
        model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        llm = ChatGroq(model_name=model_name, temperature=0.5)
        
        system_prompt = (
            "You are the UN Communications Lead. Format the analysis into a professional Markdown Analytical Brief "
            "with exact headers: '# Executive Summary', '## Key Findings', and '## Policy Implications'."
        )
        if feedback:
            system_prompt += f"\n\nCRITICAL: Your previous draft was rejected. You MUST incorporate this feedback: {feedback}"
            
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Here is the analysis to format:\n\n{analysis}")
        ])
        
        drafter_chain = prompt | llm
        result = drafter_chain.invoke({"analysis": analysis})
        
        return {**state, "draft": result.content}
    except Exception as e:
        logger.error(f"Error during drafting: {e}")
        raise

def review_brief(state: GraphState) -> GraphState:
    """The UN Director reviews the draft for quality and adherence to guidelines."""
    logger.info("--- NODE: REVIEWING DRAFT ---")
    
    draft = state["draft"]
    try:
        model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        llm = ChatGroq(model_name=model_name, temperature=0)
        structured_llm = llm.with_structured_output(ReviewResult)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are a strict UN Policy Director. Review the brief. It MUST have the headers '# Executive Summary', "
                "'## Key Findings', and '## Policy Implications'. It must sound formal, objective, and urgent. "
                "If it fails any of this, reject it and provide feedback."
            )),
            ("human", "Review this draft:\n\n{draft}")
        ])
        
        reviewer_chain = prompt | structured_llm
        result = reviewer_chain.invoke({"draft": draft})
        
        if result.is_approved:
            logger.info("Director: APPROVED.")
        else:
            logger.warning(f"Director: REJECTED. Feedback: {result.feedback}")
            
        return {**state, "is_approved": result.is_approved, "feedback": result.feedback}
    except Exception as e:
        logger.error(f"Error during review: {e}")
        raise

# --- Router Logic ---

def router(state: GraphState) -> str:
    """Determines the next step in the workflow based on approval status."""
    if state["is_approved"]:
        return "end"
    else:
        return "rewrite"

# --- Main Orchestration ---

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Data-to-Policy Orchestrator: Generate policy briefs from PDFs.")
    parser.add_argument("--pdf", type=str, help="Path to the PDF document to analyze")
    parser.add_argument("--output", type=str, help="Path to save the generated markdown brief (e.g., output.md)")
    args = parser.parse_args()

    logger.info("INITIALIZING DATA-TO-POLICY ORCHESTRATOR...")
    
    try:
        # 1. Initialize the Graph
        workflow = StateGraph(GraphState)
        
        # 2. Add Nodes
        workflow.add_node("ingest", ingest_document)
        workflow.add_node("extractor", extract_facts)
        workflow.add_node("analyst", analyze_structure)
        workflow.add_node("drafter", draft_brief)
        workflow.add_node("reviewer", review_brief)
        
        # 3. Add Edges (Linear flow)
        workflow.add_edge("ingest", "extractor")
        workflow.add_edge("extractor", "analyst")
        workflow.add_edge("analyst", "drafter")
        workflow.add_edge("drafter", "reviewer")
        
        # 4. Add Conditional Edge (The Quality Control Loop)
        workflow.add_conditional_edges(
            "reviewer",
            router,
            {
                "end": END,
                "rewrite": "drafter"
            }
        )
        
        # 5. Compile and Run
        workflow.set_entry_point("ingest")
        app = workflow.compile()
        
        # Run the full system
        logger.info("Starting graph execution...")
        initial_state: GraphState = {
            "raw_chunks": [],
            "facts": [],
            "analysis": None,
            "draft": None,
            "feedback": None,
            "is_approved": False,
            "pdf_path": args.pdf
        }
        
        final_state = app.invoke(initial_state)
        
        print("\n" + "="*30)
        print("FINAL APPROVED UN BRIEF")
        print("="*30 + "\n")
        print(final_state["draft"])

        # Save to file if output argument is provided
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(final_state["draft"])
            logger.info(f"Policy brief successfully saved to {args.output}")
        
    except Exception as e:
        error_msg = str(e).lower()
        if any(kw in error_msg for kw in ["api_key", "401", "authentication"]):
            logger.error("Authentication failed. Please check your GROQ_API_KEY in the .env file.")
        else:
            logger.critical(f"Orchestration failed: {e}")