import os
import pandas as pd
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
    CSVLoader
)
from langchain_core.documents import Document

def load_document(file_path: str) -> list[Document]:
    """
    Load a single document based on its extension.
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    try:
        if ext == '.pdf':
            loader = PyPDFLoader(file_path)
            return loader.load()
        elif ext == '.txt':
            loader = TextLoader(file_path, encoding='utf-8')
            return loader.load()
        elif ext == '.docx':
            loader = Docx2txtLoader(file_path)
            return loader.load()
        elif ext == '.csv':
            loader = CSVLoader(file_path, encoding='utf-8')
            return loader.load()
        elif ext in ['.xlsx', '.xls']:
            # Use pandas for Excel files
            df = pd.read_excel(file_path)
            # Convert each row to a document
            content = []
            for index, row in df.iterrows():
                row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                doc = Document(page_content=row_str, metadata={"source": file_path, "row": index})
                content.append(doc)
            return content
        else:
            raise ValueError(f"Unsupported file extension: {ext}")
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return []

def load_documents(file_paths: list[str]) -> list[Document]:
    """
    Load multiple documents and combine them into a single list.
    """
    documents = []
    for path in file_paths:
        docs = load_document(path)
        documents.extend(docs)
    return documents
