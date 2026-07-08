import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from .config import GEMINI_MODEL, SYSTEM_PROMPT

def get_llm():
    """
    Initialize and return the Google Gemini LLM.
    Assumes GEMINI_API_KEY is in environment variables.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set.")
        
    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        temperature=0.0, # Zero temperature for strict extraction
        google_api_key=api_key
    )

def get_prompt_template():
    """
    Return the strict prompt template.
    """
    return PromptTemplate(
        template=SYSTEM_PROMPT,
        input_variables=["context", "question"]
    )

def generate_answer(question: str, context: str) -> str:
    """
    Generate an answer using the LLM and the provided context.
    """
    llm = get_llm()
    prompt = get_prompt_template()
    
    chain = prompt | llm
    
    response = chain.invoke({
        "context": context,
        "question": question
    })
    
    return response.content
