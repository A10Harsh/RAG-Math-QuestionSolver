import os
import asyncio
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory 
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_community.vectorstores import FAISS
from pyvis.network import Network

# loaading the env file
load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


app = Flask(__name__)
CORS(app)


try:
    embeddings_model = OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=OPENAI_API_KEY
    )
except Exception as e:
    print(f"Warning: Could not initialize Embeddings. {e}")
    embeddings_model = None


faiss_store = None
if embeddings_model:
    try:
        if os.path.exists("merged_faiss_store_openAi"):
            faiss_store = FAISS.load_local(
                "merged_faiss_store_openAi", 
                embeddings_model, 
                allow_dangerous_deserialization=True
            )
            print("Success: FAISS index loaded.")
        else:
            print("Warning: 'merged_faiss_store_openAi' folder not found. RAG will be disabled.")
    except Exception as e:
        print(f"Error loading FAISS: {e}")


llm_registry = {
    "gemini": ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GOOGLE_API_KEY,
      
    ),
    "gpt-mini": ChatOpenAI(
        model="gpt-5-mini",
        openai_api_key=OPENAI_API_KEY,
      
    ),

    "gpt-nano": ChatOpenAI(
        model="gpt-5-nano", 
        openai_api_key=OPENAI_API_KEY,
     
    )
}


graph_llm = ChatOpenAI(
    model="gpt-4.1-2025-04-14", 
    openai_api_key=OPENAI_API_KEY,
)
llm_transformer = LLMGraphTransformer(
    llm=graph_llm, 
    allowed_nodes=["Person", "Object", "Number", "Concept"]
)



def visualize_graph(graph_document):
    """Generates a visual graph HTML file with a unique ID to prevent overwrites."""
    print("Starting graph visualization...")
    
    net = Network(height="600px", width="100%", directed=True,
                  notebook=False, bgcolor="#222222", font_color="white")


    if not hasattr(graph_document, 'nodes') or not hasattr(graph_document, 'relationships'):
        return None

    nodes = graph_document.nodes
    relationships = graph_document.relationships
    

    node_dict = {node.id: node for node in nodes}
    

    for node_id, node in node_dict.items():
        label = getattr(node, 'label', str(node_id)) # Use 'id' if 'label' missing
        net.add_node(node_id, label=f"{node_id} ({node.type})", title=node_id)


    for rel in relationships:
        try:
            if rel.source.id in node_dict and rel.target.id in node_dict:
                net.add_edge(rel.source.id, rel.target.id, label=rel.type.lower())
        except Exception as e:
            print(f"Edge error: {e}")


    try:
        os.makedirs("graphs", exist_ok=True)
        unique_id = uuid.uuid4()
        output_file = f"graphs/graph_{unique_id}.html"
        net.save_graph(output_file)
        print(f"Graph saved to {output_file}")
        return output_file
    except Exception as e:
        print(f"Error saving graph: {e}")
        return None

async def generate_knowledge_graph(text):
    """Async function to extract graph data."""
    try:
        documents = [Document(page_content=text)]
        # Await the asynchronous transformation
        graph_documents = await llm_transformer.aconvert_to_graph_documents(documents)
        
        if not graph_documents:
            return [], None

        graph_doc = graph_documents[0]
        
        # Generate Visualization
        file_path = visualize_graph(graph_doc)
        
        # Extract Triplets
        triplets = [(rel.source.id, rel.type, rel.target.id) for rel in graph_doc.relationships]
        return triplets, file_path
        
    except Exception as e:
        print(f"Graph Gen Error: {e}")
        return [], None

def retrieve_documents(query):
    """Safely retrieves documents from FAISS."""
    if not faiss_store:
        return []
    
    try:

        results = faiss_store.similarity_search_with_score(query, k=3)

        for doc, score in results:
            print(f"[RAG] Found: {doc.page_content[:50]} Score: {score}")
        return results
    except Exception as e:
        print(f"RAG Search Error: {e}")
        return []

def reconstruct_chat_history(history_list):
    messages = []
    for msg in history_list:
        if msg.get('role') == 'user':
            messages.append(HumanMessage(content=msg.get('content', '')))
        elif msg.get('role') == 'ai':
            messages.append(AIMessage(content=msg.get('content', '')))
    return messages


@app.route('/graphs/<path:filename>') #  ENDPOINT 
def serve_graph(filename):
    """Serves the generated HTML graph files to the frontend."""
    return send_from_directory('graphs', filename)

@app.route('/api/process', methods=['POST'])
def process_request():
    data = request.json
    
    user_input = data.get('question') or data.get('input')
    model_choice = data.get('model', 'gemini')
    mode = data.get('mode', 'solve')
    history_json = data.get('history', [])
    verify = data.get('verify', False)
    genearteGraph = data.get('generate_graph', True)
    if not user_input and mode != 'verify_only':
        return jsonify({"error": "No input provided"}), 400

    primary_llm = llm_registry.get(model_choice, llm_registry['gemini'])


    if mode == 'solve':
        print(f"--- SOLVE | Model: {model_choice} ---")


        rag_results = retrieve_documents(user_input)
        rag_context = "\n".join([d.page_content for d, s in rag_results]) if rag_results else "No similar context found."

        if genearteGraph:
            print("Generating Knowledge Graph...")
            try:
                triplets, graph_file = asyncio.run(generate_knowledge_graph(user_input))
            except Exception as e:
                print(f"Async Execution Error: {e}")
        else:
            print(" Knowledge Graph generation is not generated.")


        solve_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful math assistant. Use the retrieved context and knowledge graph to solve the problem. Use LaTeX for math."),
            ("human", """
            Problem: {question}
            
            Knowledge Graph Evidence: {graph}
            
            Retrieved Context: {context}
            
            Provide a step-by-step solution:
            """)
        ])

        chain = solve_prompt | primary_llm | StrOutputParser()
        
        try:
            answer = chain.invoke({
                "question": user_input,
                "graph": str(triplets),
                "context": rag_context
            })
        except Exception as e:
            return jsonify({"error": f"LLM Error: {str(e)}"}), 500


        verification_result = None
        if verify:
            verifier_llm = llm_registry['gpt-mini'] if 'gemini' in model_choice else llm_registry['gemini']
            verify_prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a strict math grader."),
                ("human", "Problem: {q}\nSolution: {a}\nIs this correct?")
            ])
            verify_chain = verify_prompt | verifier_llm | StrOutputParser()
            verification_result = verify_chain.invoke({"q": user_input, "a": answer})
        graph_filename = os.path.basename(graph_file) if graph_file else None
        return jsonify({
            "type": "solution",
            "answer": answer,
            "triplets": triplets,
            "graph_file": graph_file,
            "context": [d.page_content for d, s in rag_results],
            "graph_file": graph_filename, # <--- Send filename only
            "verification": verification_result
        })


    elif mode == 'chat':
        print(f"--- CHAT | Model: {model_choice} ---")
        history_objs = reconstruct_chat_history(history_json)
        
        chat_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful tutor."),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}")
        ])
        
        chain = chat_prompt | primary_llm | StrOutputParser()
        response = chain.invoke({"history": history_objs, "input": user_input})
        
        return jsonify({"type": "chat", "answer": response})


    elif mode == 'verify_only':
        answer_to_verify = data.get('answer_to_verify')
        print("--- VERIFY ONLY ---")
        
        verifier_llm = llm_registry['gpt-mini']
        verify_prompt = ChatPromptTemplate.from_messages([
            ("system", "Evaluate the correctness of the following solution."),
            ("human", "Problem: {q}\nProposed Solution: {a}")
        ])
        chain = verify_prompt | verifier_llm | StrOutputParser()
        result = chain.invoke({"q": user_input, "a": answer_to_verify})
        
        return jsonify({"type": "verification", "verification": result})

    return jsonify({"error": "Invalid mode"}), 400

if __name__ == '__main__':
    os.makedirs("graphs", exist_ok=True)
    app.run(debug=True, port=5000)