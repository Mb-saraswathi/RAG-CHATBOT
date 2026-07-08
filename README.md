# Enterprise RAG Chatbot

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white)

A production-quality Retrieval-Augmented Generation (RAG) chatbot built with Python and Streamlit. This application allows users to upload multiple documents and interactively ask questions about them. The chatbot strictly answers based *only* on the provided context to prevent hallucination.

---

## 🎯 Features

- **Multi-document RAG**: Upload multiple files and query across all of them seamlessly.
- **Extensive File Support**: Native support for `.pdf`, `.csv`, `.xlsx`, `.txt`, and `.docx`.
- **Zero Hallucination**: Strict system prompting ensures the bot replies with "I couldn't find that information in the uploaded documents." if the answer isn't present in the source files.
- **Source Citations**: Transparently displays which documents and specific chunks were used to generate the answer, along with FAISS similarity scores.
- **Modern UI**: Dark-themed, responsive, gradient-styled UI with a typing animation.
- **Export Options**: Download your chat history as a `.txt` or `.pdf` file.
- **Persistent Vector Store**: Uses FAISS for efficient local embedding storage and similarity search.

---

## 🖼️ Screenshots

*Placeholder for App Interface Screenshot*
> *(Upload an image of the main chat interface here)*

*Placeholder for Source Citation Screenshot*
> *(Upload an image showing the expanded sources here)*

---

## 🏗️ Architecture

```mermaid
graph TD
    A[User Uploads Documents] --> B(Extract Text)
    B --> C(Chunk Text: 1000 tokens)
    C --> D[Generate Embeddings: all-MiniLM-L6-v2]
    D --> E[(FAISS Vector Database)]
    
    F[User Asks Question] --> G[Similarity Search Top-K=5]
    E -.-> G
    G --> H[Build Prompt with Context]
    H --> I[Google Gemini 2.5 Flash]
    I --> J[Display Answer + Sources]
```

---

## 💻 Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io/)
- **Backend**: Python 3.11+
- **LLM**: Google Gemini 2.5 Flash (`langchain-google-genai`)
- **Embeddings**: `sentence-transformers` (`all-MiniLM-L6-v2`) via `langchain-huggingface`
- **Vector Database**: FAISS (`faiss-cpu`)
- **Framework**: [LangChain](https://www.langchain.com/)

---

## 📂 Folder Structure

```text
rag-chatbot/
│
├── app.py                   # Main Streamlit application
├── requirements.txt         # Project dependencies
├── .env.example             # Template for environment variables
├── README.md                # Project documentation
│
├── assets/
│   └── style.css            # Custom UI styling
│
├── utils/
│   ├── config.py            # Global configuration (model names, chunk sizes)
│   ├── loader.py            # Document loading logic (PDF, CSV, XLSX, etc.)
│   ├── splitter.py          # Text chunking logic
│   ├── embeddings.py        # Embedding generation & FAISS DB management
│   ├── retriever.py         # Vector similarity search logic
│   └── chat.py              # LLM integration and prompt construction
│
├── uploads/                 # Temporary storage for uploaded files (auto-created)
└── vectorstore/             # Local FAISS database storage (auto-created)
```

---

## 🚀 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/rag-chatbot.git
   cd rag-chatbot
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**:
   Copy the example environment file and add your Google Gemini API key:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and set:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   ```

---

## 🏃‍♂️ Running the App

Start the Streamlit server:

```bash
streamlit run app.py
```

The application will automatically open in your default web browser at `http://localhost:8501`.

---

## ☁️ Deployment

This app can be seamlessly deployed on various cloud platforms:

- **Streamlit Community Cloud**: Connect your GitHub repository, add the `GEMINI_API_KEY` to the app's Secrets manager, and deploy.
- **Hugging Face Spaces**: Create a Streamlit Space, upload the files, and add the API key to the Space secrets.
- **Render**: Create a Web Service using a Docker container or Python native runtime.

---

## 🔮 Future Improvements

- Add support for other Vector Databases (Pinecone, Chroma, Qdrant).
- Implement metadata filtering (e.g., search only within a specific uploaded file).
- Add user authentication and personalized chat histories.
- Integrate OCR for scanned PDFs and images.
