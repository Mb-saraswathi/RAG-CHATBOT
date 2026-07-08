import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from .config import VECTORSTORE_DIR, EMBEDDING_MODEL

def get_embeddings_model():
    """
    Initialize and return the Google Generative AI embeddings model.
    Uses the Gemini API key from environment variables.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set.")
    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key
    )

def create_and_save_vectorstore(chunks: list[Document]) -> FAISS:
    """
    Create a FAISS vectorstore from document chunks and save it to disk.
    """
    embeddings = get_embeddings_model()
    vectorstore = FAISS.from_documents(chunks, embeddings)
    
    # Save locally
    os.makedirs(VECTORSTORE_DIR, exist_ok=True)
    vectorstore.save_local(str(VECTORSTORE_DIR))
    
    return vectorstore

def load_vectorstore() -> FAISS:
    """
    Load the FAISS vectorstore from disk if it exists.
    Returns None if no vectorstore is found.
    """
    if not os.path.exists(os.path.join(VECTORSTORE_DIR, "index.faiss")):
        return None
        
    embeddings = get_embeddings_model()
    try:
        vectorstore = FAISS.load_local(
            str(VECTORSTORE_DIR), 
            embeddings,
            allow_dangerous_deserialization=True # Required for loading FAISS index in LangChain
        )
        return vectorstore
    except Exception as e:
        print(f"Error loading vectorstore: {e}")
        return None
