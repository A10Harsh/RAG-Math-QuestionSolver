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