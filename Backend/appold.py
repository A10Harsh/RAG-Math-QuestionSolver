from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv

# LangChain Imports
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser

# Your Custom Modules (Mocked for this demonstration)


# graph generation function 
from dotenv import load_dotenv
import os
from langchain_openai import ChatOpenAI
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_core.documents import Document
from langchain_core.documents import Document
from pyvis.network import Network
import asyncio
# Load environment variables
load_dotenv()

# Access API key and model from .env
api_key = os.getenv("OPENAI_API_KEY")
model_name =  "gpt-5-nano-2025-08-07"

# Initialize the embedding model
llm_model = ChatOpenAI(
    model=model_name,
    openai_api_key=api_key,
)
llm_transformer = LLMGraphTransformer(llm=llm_model,allowed_nodes=["Person", "Object", "Number"],)




def visualize_graph(graph_documents, i):
    print("Starting graph visualization...")  # DEBUG print

    net = Network(height="600px", width="100%", directed=True,
                  notebook=False, bgcolor="#222222", font_color="white")

    doc = graph_documents[0]

    # Validate structure
    if not hasattr(doc, 'nodes') or not hasattr(doc, 'relationships'):
        print("Invalid graph_document structure.")
        return

    nodes = doc.nodes
    relationships = doc.relationships

    print(f"Found {len(nodes)} nodes and {len(relationships)} relationships.")  # DEBUG print

    node_dict = {node.id: node for node in nodes}
    valid_edges = []
    valid_node_ids = set()

    for rel in relationships:
        try:
            if rel.source.id in node_dict and rel.target.id in node_dict:
                valid_edges.append(rel)
                valid_node_ids.update([rel.source.id, rel.target.id])
        except Exception as e:
            print(f"Error processing relationship: {e}")

    for node_id in valid_node_ids:
        node = node_dict[node_id]
        label = getattr(node, 'label', str(node_id))
        net.add_node(node_id, label=label)

    for rel in valid_edges:
        try:
            net.add_edge(rel.source.id, rel.target.id, label=rel.type.lower())
        except Exception as e:
            print(f"Error adding edge: {e}")

    # Save the graph
    try:
        os.makedirs("graphs", exist_ok=True)
        output_file = f"graphs/graph{i}.html"
        net.save_graph(output_file)
        abs_path = os.path.abspath(output_file)
        print(f"Graph saved to {abs_path}")
    except Exception as e:
        print(f"Error saving graph: {e}")


async def knowledgegraph(text):
        
    documents = [Document(page_content=text)]
    graph_documents = await llm_transformer.aconvert_to_graph_documents(documents)
    print (graph_documents)
    print(f"Nodes:{graph_documents[0].nodes}")
    print(f"Relationships:{graph_documents[0].relationships}")

    graph_doc = graph_documents[0]

    visualize_graph(graph_documents,1)
    # 2. Use a list comprehension to extract the triplets
    triplets = [(rel.source.id, rel.type, rel.target.id) for rel in graph_doc.relationships]

    # --- Print the final list of triplets ---
    return(triplets)

# Retriveing the modules 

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

load_dotenv()

# --- 1. Model Initialization ---
api_key = os.getenv("OPENAI_API_KEY", "mock-key")
google_api_key = os.getenv("google_api_key", "mock-key")

llm_registry = {
    "gemini": ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key=google_api_key,
        temperature=0.7
    ),
    "gpt-mini": ChatOpenAI(
        model="gpt-4o-mini",
        openai_api_key=api_key,
        temperature=0.7
    ),
    "gpt-nano": ChatOpenAI(
        model="gpt-4o-mini", # Fallback
        openai_api_key=api_key,
        temperature=0.7
    )
}

app = Flask(__name__)
CORS(app)

# --- Helper Functions ---

def get_verifier_model(main_model_name):
    """Selects a different model for verification."""
    if "gemini" in main_model_name:
        return llm_registry["gpt-mini"]
    else:
        return llm_registry["gemini"]

def reconstruct_chat_history(history_list):
    """Converts JSON history list back to LangChain Message objects."""
    messages = []
    for msg in history_list:
        if msg['role'] == 'user':
            messages.append(HumanMessage(content=msg['content']))
        elif msg['role'] == 'ai':
            messages.append(AIMessage(content=msg['content']))
    return messages

# --- Main API Endpoint ---

@app.route('/api/process', methods=['POST'])
def process_request():
    # NOTE: Async keywords (async/await) removed to prevent Event Loop errors
    data = request.json
    
    # Inputs
    user_input = data.get('question') or data.get('input')
    model_choice = data.get('model', 'gemini')
    mode = data.get('mode', 'solve')
    history_json = data.get('history', [])
    
    should_verify = data.get('verify', False) 
    
    primary_llm = llm_registry.get(model_choice, llm_registry['gemini'])

    # --- MODE 1: SOLVE (New Problem) ---
    if mode == 'solve':
        print(f"--- Mode: SOLVE | Model: {model_choice} | Verify: {should_verify} ---")
        
        # 1. Knowledge Graph & RAG
        # Changed to synchronous call
        graph_triplets = knowledgegraph(user_input)

        try:
            docs = solutionTemplate(user_input)
        except:
             docs = []

        context_text = "\n".join([d.page_content for d in docs[:3]]) if docs else "No context found."
        
        # 2. Generate Solution
        solve_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful math assistant. Use the retrieved context and knowledge graph to solve the user problem step-by-step. Use LaTeX for math expressions."),
            ("human", """
            Problem: {question}
            Knowledge Graph Evidence: {graph}
            Retrieved Similar Problems: {context}
            Provide a clear solution:
            """)
        ])
        
        solve_chain = solve_prompt | primary_llm | StrOutputParser()
        
        # Changed .ainvoke() to .invoke()
        main_answer = solve_chain.invoke({
            "question": user_input,
            "graph": str(graph_triplets),
            "context": context_text
        })
        
        # 3. Optional Verification
        verification_result = None
        if should_verify:
            verifier_llm = get_verifier_model(model_choice)
            verify_prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a strict math grader. Evaluate if the solution is correct."),
                ("human", "Problem: {question}\n\nProposed Solution: {answer}")
            ])
            verify_chain = verify_prompt | verifier_llm | StrOutputParser()
            
            # Changed .ainvoke() to .invoke()
            verification_result = verify_chain.invoke({
                "question": user_input,
                "answer": main_answer
            })

        return jsonify({
            "type": "solution",
            "answer": main_answer,
            "verification": verification_result,
            "triplets": graph_triplets,
            "context": [d.page_content for d in docs[:3]] if docs else []
        })

    # --- MODE 2: CHAT (Follow-up) ---
    elif mode == 'chat':
        print(f"--- Mode: CHAT | Model: {model_choice} ---")
        chat_history_objs = reconstruct_chat_history(history_json)
        
        chat_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a math tutor. The user has follow-up questions. Use LaTeX for math."),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}")
        ])
        
        chat_chain = chat_prompt | primary_llm | StrOutputParser()
        
        # Changed .ainvoke() to .invoke()
        chat_response = chat_chain.invoke({
            "history": chat_history_objs,
            "input": user_input
        })
        
        return jsonify({
            "type": "chat",
            "answer": chat_response
        })

    # --- MODE 3: VERIFY_ONLY ---
    elif mode == 'verify_only':
        print(f"--- Mode: VERIFY ONLY ---")
        answer_to_verify = data.get('answer_to_verify') 
        
        verifier_llm = get_verifier_model(model_choice)
        verify_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a strict math grader. Evaluate if the solution is correct."),
            ("human", "Problem: {question}\n\nProposed Solution: {answer}")
        ])
        verify_chain = verify_prompt | verifier_llm | StrOutputParser()
        
        # Changed .ainvoke() to .invoke()
        verification_result = verify_chain.invoke({
            "question": user_input,
            "answer": answer_to_verify
        })
        
        return jsonify({
            "type": "verification",
            "verification": verification_result
        })

    return jsonify({"error": "Invalid mode"}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)