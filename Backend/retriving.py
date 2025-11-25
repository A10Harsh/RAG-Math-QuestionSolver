import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import langchain  
from langchain_community.vectorstores import FAISS
import os
from huggingface_hub import InferenceClient
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Access API key and model from .env
api_key = os.getenv("OPENAI_API_KEY")
model_name =  "text-embedding-3-small"

# Initialize the embedding model
embeddingsModel = OpenAIEmbeddings(
    model=model_name,
    openai_api_key=api_key,
)


faissStoreOpenAi = FAISS.load_local(
   "merged_faiss_store_openAi", embeddingsModel, allow_dangerous_deserialization=True
)




def solutionTemplate(query):
# Run similarity search with scores
    # This returns tuples of (document, similarity_score)
    results = faissStoreOpenAi .similarity_search_with_score(query, k=3)  # Change k as needed

    for doc, score in results:
        print(f"Score: {score}")
        print(f"Content: {doc.page_content}")
        print("="*50)
    
    return results