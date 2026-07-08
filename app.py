import os
import time
import shutil
import fitz  # PyMuPDF
import streamlit as st
from dotenv import load_dotenv

from utils.config import ASSETS_DIR, UPLOADS_DIR, VECTORSTORE_DIR
from utils.loader import load_documents
from utils.splitter import split_documents
from utils.embeddings import create_and_save_vectorstore
from utils.retriever import retrieve_relevant_chunks
from utils.chat import generate_answer

# Load environment variables
load_dotenv()

# Streamlit Page Config
st.set_page_config(
    page_title="Enterprise RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
# def load_css():
#     css_path = os.path.join(ASSETS_DIR, "style.css")
#     if os.path.exists(css_path):
#         with open(css_path, "r") as f:
#             st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# load_css()

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "knowledge_base_ready" not in st.session_state:
    st.session_state.knowledge_base_ready = os.path.exists(os.path.join(VECTORSTORE_DIR, "index.faiss"))
if "processing_time" not in st.session_state:
    st.session_state.processing_time = 0

def clear_chat():
    st.session_state.messages = []

def reset_knowledge_base():
    # Remove files
    if os.path.exists(UPLOADS_DIR):
        shutil.rmtree(UPLOADS_DIR)
        os.makedirs(UPLOADS_DIR)
    if os.path.exists(VECTORSTORE_DIR):
        shutil.rmtree(VECTORSTORE_DIR)
        os.makedirs(VECTORSTORE_DIR)
    st.session_state.knowledge_base_ready = False
    st.session_state.messages = []
    st.success("Knowledge Base Reset Successfully!")

def generate_chat_export_txt():
    content = "Chat History\n\n"
    for msg in st.session_state.messages:
        role = "User" if msg["role"] == "user" else "Assistant"
        content += f"{role}: {msg['content']}\n\n"
    return content

def generate_chat_export_pdf():
    doc = fitz.open()
    page = doc.new_page()
    text = "Chat History\n\n"
    for msg in st.session_state.messages:
        role = "User" if msg["role"] == "user" else "Assistant"
        text += f"{role}: {msg['content']}\n\n"
    
    # Simple pagination wrapper for basic text
    rect = fitz.Rect(50, 50, 550, 800)
    page.insert_textbox(rect, text, fontsize=12, fontname="helv", align=0)
    
    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes

# --- Sidebar ---
with st.sidebar:
    st.title("📚 Document Manager")
    
    # Check for API Key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_google_gemini_api_key_here":
        st.error("⚠️ GEMINI_API_KEY is missing or invalid in .env file.")
        st.stop()
        
    uploaded_files = st.file_uploader(
        "Upload your documents (PDF, CSV, XLSX, TXT, DOCX)",
        type=["pdf", "csv", "xlsx", "txt", "docx"],
        accept_multiple_files=True
    )
    
    if st.button("Process Documents", type="primary", use_container_width=True):
        if not uploaded_files:
            st.warning("Please upload at least one document.")
        else:
            with st.spinner("Processing documents..."):
                start_time = time.time()
                
                # Save uploaded files to disk
                saved_paths = []
                for file in uploaded_files:
                    path = os.path.join(UPLOADS_DIR, file.name)
                    with open(path, "wb") as f:
                        f.write(file.getbuffer())
                    saved_paths.append(path)
                
                # RAG Pipeline
                st.info("Loading documents...")
                docs = load_documents(saved_paths)
                
                if not docs:
                    st.error("Failed to extract text from documents. They might be corrupted or empty.")
                else:
                    st.info("Chunking text...")
                    chunks = split_documents(docs)
                    
                    st.info("Generating embeddings and building FAISS index...")
                    create_and_save_vectorstore(chunks)
                    
                    st.session_state.knowledge_base_ready = True
                    st.session_state.processing_time = round(time.time() - start_time, 2)
                    st.success(f"Processing complete in {st.session_state.processing_time}s!")
    
    st.markdown("---")
    st.subheader("Controls")
    st.button("Clear Chat", on_click=clear_chat, use_container_width=True)
    st.button("Reset Knowledge Base", on_click=reset_knowledge_base, use_container_width=True)
    
    if st.session_state.messages:
        st.markdown("---")
        st.subheader("Exports")
        txt_data = generate_chat_export_txt()
        st.download_button("Download as TXT", data=txt_data, file_name="chat_history.txt", mime="text/plain", use_container_width=True)
        
        pdf_data = generate_chat_export_pdf()
        st.download_button("Download as PDF", data=pdf_data, file_name="chat_history.pdf", mime="application/pdf", use_container_width=True)

# --- Main Content ---
st.title("🤖 Enterprise RAG Chatbot")

if not st.session_state.knowledge_base_ready:
    st.info("👋 Welcome! Please upload documents in the sidebar and click 'Process Documents' to begin.")
else:
    # Display Chat History
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sources" in msg and msg["sources"]:
                with st.expander("View Sources"):
                    for idx, source in enumerate(msg["sources"]):
                        st.markdown(f"**Source {idx+1}:** {source['file']}")
                        st.caption(f"Score: {source['score']} | Content Snippet: {source['content'][:100]}...")

    # Chat Input
    if prompt := st.chat_input("Ask a question about your documents..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # Generate Assistant Response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                start_q_time = time.time()
                
                # Retrieve context
                results = retrieve_relevant_chunks(prompt)
                
                if not results:
                    response_text = "I couldn't find that information in the uploaded documents."
                    sources_list = []
                else:
                    # Combine context
                    context_text = "\n\n".join([doc.page_content for doc, score in results])
                    
                    try:
                        # Generate answer via Gemini
                        response_text = generate_answer(prompt, context_text)
                        
                        # Format sources
                        sources_list = []
                        for doc, score in results:
                            src_name = os.path.basename(doc.metadata.get("source", "Unknown"))
                            # Distance in FAISS L2 means lower score is more similar
                            sources_list.append({
                                "file": src_name,
                                "score": round(score, 4),
                                "content": doc.page_content
                            })
                    except Exception as e:
                        response_text = f"An error occurred while generating the answer: {str(e)}"
                        sources_list = []
                
                # Typing animation effect
                message_placeholder = st.empty()
                full_response = ""
                for chunk in response_text.split(" "):
                    full_response += chunk + " "
                    time.sleep(0.02)
                    message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)
                
                # Show sources
                if sources_list:
                    with st.expander("View Sources"):
                        for idx, source in enumerate(sources_list):
                            st.markdown(f"**Source {idx+1}:** {source['file']}")
                            st.caption(f"Score: {source['score']} | Content Snippet: {source['content'][:100]}...")
                
                st.caption(f"Response generated in {round(time.time() - start_q_time, 2)}s")
                
                # Add assistant message to history
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response_text,
                    "sources": sources_list
                })
