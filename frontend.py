import streamlit as st
import os
import requests
from urllib.parse import quote

# ---------------- CONFIG ----------------

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: #0b1120;
    color: #e5e7eb;
}
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263247;
}
.block-container {
    padding-top: 2.2rem;
    max-width: 1450px;
}
.hero {
    padding: 26px 30px;
    border: 1px solid #293750;
    border-radius: 18px;
    background: linear-gradient(120deg,#172554,#172033 65%,#172033);
    margin-bottom: 25px;
}
.hero h1 {
    color: #f8fafc;
    font-size: 32px;
    margin: 0;
}
.hero p {
    color: #a5b4fc;
    margin: 8px 0 0 0;
}
.metric-card {
    background: #151f32;
    border: 1px solid #293750;
    border-radius: 15px;
    padding: 20px;
    min-height: 115px;
}
.metric-label {
    color: #94a3b8;
    font-size: 13px;
}
.metric-value {
    color: #f8fafc;
    font-size: 27px;
    font-weight: 750;
    margin-top: 8px;
}
.section-card {
    background: #151f32;
    border: 1px solid #293750;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}
.source-card {
    background: #111c30;
    border-left: 3px solid #818cf8;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 7px 0;
}
.stButton > button {
    border-radius: 9px;
    font-weight: 600;
    min-height: 42px;
}
.stChatMessage {
    border: 1px solid #293750;
    border-radius: 13px;
}
h2, h3 {
    color: #f8fafc;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "documents" not in st.session_state:
    st.session_state.documents = []

if "messages" not in st.session_state:
    st.session_state.messages = []

if "total_questions" not in st.session_state:
    st.session_state.total_questions = 0


# ---------------- API FUNCTIONS ----------------

def check_backend():
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        return False


def upload_document(uploaded_file):
    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            "application/pdf"
        )
    }

    response = requests.post(
        f"{API_URL}/documents/upload",
        files=files,
        timeout=60
    )
    response.raise_for_status()
    return response.json()


def index_document(filename):
    safe_filename = quote(filename, safe="")

    response = requests.post(
        f"{API_URL}/documents/index/{safe_filename}",
        timeout=300
    )
    response.raise_for_status()
    return response.json()


def ask_question(question, mode="document"):
    response = requests.post(
        f"{API_URL}/documents/ask",
        json={"question": question, "top_k": 3, "mode": mode},
        timeout=180
    )
    response.raise_for_status()
    return response.json()


def show_sources(sources):
    if sources:
        st.markdown("**Sources**")
        for source in sources:
            filename = source.get("filename", "Unknown document")
            page = source.get("page", "N/A")
            st.markdown(
                f'<div class="source-card">📄 {filename} '
                f'<span style="color:#a5b4fc">— Page {page}</span></div>',
                unsafe_allow_html=True
            )


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("## 📚 KnowledgeHub AI")
    st.caption("Your Intelligent Document Workspace")
    st.divider()

    st.markdown("#### WORKSPACE")

    page = st.radio(
        "Navigation",
        ["AI Workspace", "Documents", "Analytics", "Settings"],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("#### SYSTEM STATUS")

    backend_online = check_backend()

    if backend_online:
        st.success("API Connected")
    else:
        st.error("API Offline")

    st.caption("FastAPI · Gemini AI")

    st.divider()
    st.markdown("#### WORKSPACE ACCOUNT")
    st.info("Demo Workspace")
    st.caption("KnowledgeHub AI · Version 0.2.0")


# ---------------- AI WORKSPACE ----------------

if page == "AI Workspace":

    st.markdown("""
    <div class="hero">
        <h1>AI Document Workspace</h1>
        <p>Upload documents, ask questions and discover information intelligently.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card("DOCUMENTS IN THIS SESSION",
                    len(st.session_state.documents))

    with col2:
        metric_card("QUESTIONS ASKED",
                    st.session_state.total_questions)

    with col3:
        metric_card("AI ENGINE", "Gemini")

    st.write("")
    upload_col, info_col = st.columns([1.5, 1])

    with upload_col:
        st.markdown("### 📤 Upload a document")

        with st.container(border=True):
            uploaded_file = st.file_uploader(
                "Select a PDF file",
                type=["pdf"],
                help="Upload a text-based PDF document."
            )

            if uploaded_file:
                st.caption(
                    f"Selected: {uploaded_file.name} · "
                    f"{uploaded_file.size / 1024:.1f} KB"
                )

            if st.button(
                "Upload and Process",
                type="primary",
                disabled=uploaded_file is None,
                use_container_width=True
            ):
                try:
                    with st.spinner("Uploading document..."):
                        upload_result = upload_document(uploaded_file)

                    filename = upload_result["filename"]

                    with st.spinner("Creating embeddings and indexing..."):
                        index_result = index_document(filename)

                    if filename not in st.session_state.documents:
                        st.session_state.documents.append(filename)

                    st.success(f"Successfully processed: {filename}")
                    st.json(index_result)

                except requests.RequestException as error:
                    st.error(f"Document processing failed: {error}")
                except Exception as error:
                    st.error(f"Unexpected error: {error}")

    with info_col:
        st.markdown("### ⚡ How it works")

        with st.container(border=True):
            st.markdown("""
            **1. Upload**

            Add your PDF document.

            **2. Index**

            KnowledgeHub extracts text and creates embeddings.

            **3. Retrieve**

            Hybrid search finds relevant information.

            **4. Ask**

            Gemini generates an answer using retrieved context.
            """)

    st.divider()
    st.markdown("### 💬 Chat with your documents")

    if not st.session_state.documents:
        st.info("Upload and process a PDF before asking questions.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            show_sources(message.get("sources", []))

    answer_mode_label = st.radio(
        "Answer Mode",
        ["Document Only", "Document + AI Insights"],
        horizontal=True,
        help="Choose whether answers should use only your PDFs or include additional AI knowledge."
    )

    answer_mode = (
        "document"
        if answer_mode_label == "Document Only"
        else "insights"
    )

    question = st.chat_input(
        "Ask a question about your documents..."
    )

    if question:
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            try:
                with st.spinner("Searching documents and generating answer..."):
                    result = ask_question(question, answer_mode)

                answer = result["answer"]
                sources = result.get("sources", [])

                st.markdown(answer)
                show_sources(sources)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

                st.session_state.total_questions += 1

            except requests.RequestException as error:
                st.error(f"AI request failed: {error}")
            except Exception as error:
                st.error(f"Unexpected error: {error}")


# ---------------- DOCUMENTS ----------------

elif page == "Documents":

    st.markdown("""
    <div class="hero">
        <h1>Document Library</h1>
        <p>View documents processed in your current session.</p>
    </div>
    """, unsafe_allow_html=True)

    st.metric("Documents in this session",
              len(st.session_state.documents))

    if st.session_state.documents:
        for filename in st.session_state.documents:
            with st.container(border=True):
                st.markdown(f"📄 **{filename}**")
                st.caption("Indexed in KnowledgeHub AI")
    else:
        st.info("No documents uploaded in this session yet.")
        st.caption("Go to AI Workspace to upload your first PDF.")


# ---------------- ANALYTICS ----------------

elif page == "Analytics":

    st.markdown("""
    <div class="hero">
        <h1>Usage Analytics</h1>
        <p>A snapshot of your current workspace activity.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        metric_card("DOCUMENTS PROCESSED",
                    len(st.session_state.documents))

    with col2:
        metric_card("QUESTIONS ASKED",
                    st.session_state.total_questions)

    st.write("")
    st.info(
        "These are session-based statistics. "
        "Persistent analytics and customer usage tracking "
        "will be added in a later development phase."
    )


# ---------------- SETTINGS ----------------

elif page == "Settings":

    st.markdown("""
    <div class="hero">
        <h1>Settings</h1>
        <p>Application details and workspace preferences.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Application Information")

    with st.container(border=True):
        st.write("**Product:** KnowledgeHub AI")
        st.write("**AI Model:** Gemini")
        st.write("**Retrieval:** Semantic Search + BM25 + RRF")
        st.write("**Reranking:** Cross-Encoder")
        st.write("**Backend:** FastAPI")
        st.write("**Vector Database:** ChromaDB")

    st.divider()
    st.markdown("### Chat Preferences")

    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.session_state.total_questions = 0
        st.success("Chat history cleared.")
        st.rerun()
