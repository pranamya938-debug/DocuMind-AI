"""Offline Streamlit lease clause auditor."""
import streamlit as st
from src.rag.ingest import ingest_pdf
from src.rag.retriever import answer_question
from src.config import INDEX_DIR, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY

st.set_page_config(page_title="Lease Clause Auditor", page_icon="📄", layout="wide")
st.title("Rental Lease & Contract Clause Auditor")
st.caption("Offline Demo — BM25 Retrieval")
st.info("Local LLM generation is unavailable because models are not installed. Dense vector retrieval is unavailable because embeddings are not configured. Answers are extracted from retrieved document passages and include source citations.")
st.sidebar.header("Configuration")
st.sidebar.write("Answer mode", "Extractive offline BM25")
st.sidebar.write("Local LLM", "Unavailable — model not installed")
st.sidebar.write("Dense retrieval", "Unavailable — embeddings not configured")
st.sidebar.write("Langfuse", "Configured credentials detected" if LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY else "Not configured")
uploaded = st.file_uploader("Upload a lease PDF", type=["pdf"])
if uploaded and st.button("Ingest and index PDF", type="primary"):
    try:
        with st.spinner("Extracting text and building the local BM25 index…"):
            info = ingest_pdf(uploaded.getvalue(), uploaded.name)
        st.session_state["lease_index"] = str(INDEX_DIR)
        st.success(f"Extracted {info['chunks']} chunks across {info['pages']} pages for the offline BM25 demo. Dense vectors: {info['vector_status']}.")
    except Exception as exc:
        st.error(str(exc))
question = st.text_input("Ask about duration, monthly rent, maintenance, lessor obligations, arbitration or security deposit")
if st.button("Ask") and question:
    try:
        result = answer_question(question)
        st.markdown("### Extracted answer")
        st.write(result["answer"])
        st.caption(f"Mode: {result['retrieval']['answer_mode']} · Retrieval {result['retrieval']['retrieval_ms']} ms · Langfuse: not configured")
        st.markdown("### Retrieved passages")
        for item in result["sources"]:
            with st.expander(f"{item['metadata']['source']} · page {item['metadata']['page']} · {item['metadata']['chunk_id']}"):
                st.write(item["text"])
        st.json(result["retrieval"])
    except Exception as exc:
        st.error(str(exc))
