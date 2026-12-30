
import streamlit as st
import requests
from urllib.parse import quote
from datetime import datetime

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="KnowledgeHub AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
    .stApp {
        background: #0b1020;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background: #111a2e;
        border-right: 1px solid #26334d;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: #17233a;
        border: 1px solid #293b59;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 15px;
    }

    .metric-label {
        color: #94a3b8;
        font-size: 13px;
    }

    .metric-value {
        font-size: 27px;
        font-weight: 700;
        color: #ffffff;
    }

    .source-card {
        background: #17233a;
        border-left: 3px solid #818cf8;
        padding: 12px;
        border-radius: 8px;
        margin-top: 8px;
    }

    .stButton > button {
        border-radius: 9px;
        font-weight: 600;
    }

    .stChatMessage {
        border: 1px solid #26334d;
        border-radius: 12px;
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
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )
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


def ask_question(question):

    response = requests.post(
        f"{API_URL}/documents/ask",
        json={
            "question": question,
            "top_k": 3
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("## 📚 KnowledgeHub AI")
    st.caption("Intelligent Document Assistant")

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Choose section",
        ["AI Workspace", "Documents", "Analytics", "Settings"],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### Backend Status")

    if check_backend():
        st.success("Backend Connected")
    else:
        st.error("Backend Offline")

    st.caption("FastAPI + Gemini AI")

    st.divider()

    st.markdown("### Account")

    st.info("Demo Workspace")

    st.caption("Authentication and subscriptions will be added later.")


# ---------------- AI WORKSPACE ----------------

if page == "AI Workspace":

    st.markdown(
        '<div class="main-title">AI Document Workspace</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Ask questions and discover insights from your documents.</div>',
        unsafe_allow_html=True
    )

    # Dashboard metrics

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Uploaded Documents</div>
            <div class="metric-value">{len(st.session_state.documents)}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Questions Asked</div>
            <div class="metric-value">{st.session_state.total_questions}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">AI Engine</div>
            <div class="metric-value">Gemini</div>
        </div>
        """, unsafe_allow_html=True)

    # Upload section

    st.markdown("### Upload your document")

    uploaded_file = st.file_uploader(
        "Choose a PDF document",
        type=["pdf"],
        help="Upload a text-based PDF document."
    )

    if uploaded_file:

        if st.button("Upload and Process Document", type="primary"):

            try:

                with st.spinner("Uploading PDF..."):

                    upload_result = upload_document(
                        uploaded_file
                    )

                filename = upload_result["filename"]

                with st.spinner("Creating embeddings and indexing document..."):

                    index_result = index_document(filename)

                if filename not in st.session_state.documents:

                    st.session_state.documents.append(filename)

                st.success(
                    f"Successfully processed: {filename}"
                )

                st.json(index_result)

            except requests.RequestException as error:

                st.error(f"Document processing failed: {error}")

            except Exception as error:

                st.error(f"Unexpected error: {error}")

    st.divider()

    # Chat section

    st.markdown("### Chat with your documents")

    if not st.session_state.documents:
        st.info(
            "Upload and process a PDF before asking questions."
        )

    # Previous messages

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                st.markdown("**Sources**")

                for source in message["sources"]:

                    st.caption(
                        f"📄 {source['filename']} — Page {source['page']}"
                    )

    question = st.chat_input(
        "Ask something about your uploaded documents..."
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

                with st.spinner("KnowledgeHub AI is thinking..."):

                    result = ask_question(question)

                answer = result["answer"]
                sources = result.get("sources", [])

                st.markdown(answer)

                if sources:

                    st.markdown("**Sources**")

                    for source in sources:

                        st.caption(
                            f"📄 {source['filename']} — Page {source['page']}"
                        )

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


# ---------------- DOCUMENTS PAGE ----------------

elif page == "Documents":

    st.title("My Documents")

    st.write("Manage your uploaded PDF documents.")

    if st.session_state.documents:

        for filename in st.session_state.documents:

            with st.container(border=True):

                st.markdown(f"📄 **{filename}**")
                st.caption("Indexed in KnowledgeHub AI")

    else:

        st.info("No documents uploaded in this session yet.")


# ---------------- ANALYTICS PAGE ----------------

elif page == "Analytics":

    st.title("Usage Analytics")

    col1, col2 = st.columns(2)

    col1.metric(
        "Documents processed",
        len(st.session_state.documents)
    )

    col2.metric(
        "Questions asked",
        st.session_state.total_questions
    )

    st.info(
        "Persistent analytics and customer usage tracking "
        "will be implemented with the account system."
    )


# ---------------- SETTINGS PAGE ----------------

elif page == "Settings":

    st.title("Settings")

    st.markdown("### Application Information")

    st.write("Product: KnowledgeHub AI")
    st.write("AI Model: Gemini")
    st.write("Retrieval: Semantic + BM25 + RRF")
    st.write("Reranking: Cross-Encoder")
    st.write("Backend: FastAPI")

    st.divider()

    if st.button("Clear Chat History"):

        st.session_state.messages = []
        st.success("Chat history cleared.")

        st.rerun()
