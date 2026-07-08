from langchain_community.vectorstores import FAISS
from .config import TOP_K
from .embeddings import load_vectorstore

def get_retriever():
    """
    Get the retriever from the local FAISS vectorstore.
    Returns None if vectorstore does not exist.
    """
    vectorstore = load_vectorstore()
    if vectorstore is None:
        return None
        
    return vectorstore.as_retriever(search_kwargs={"k": TOP_K})

def retrieve_relevant_chunks(question: str):
    """
    Retrieve relevant document chunks for a given question.
    """
    retriever = get_retriever()
    if not retriever:
        return []
    
    # Using similarity_search_with_score to get similarity scores
    vectorstore = load_vectorstore()
    if not vectorstore:
        return []
        
    results = vectorstore.similarity_search_with_score(question, k=TOP_K)
    return results
