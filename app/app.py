# app/app.py
import os
from fastapi import FastAPI
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_core.documents import Document
from neo4j import GraphDatabase

app = FastAPI()

# Configuration
OLLAMA_HOST = os.getenv("OLLAMA_HOST")
NEO4J_URL = os.getenv("NEO4J_URL")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

# Initialize clients (outside of endpoints for efficiency)
try:
    # Connect to Neo4j
    neo4j_driver = GraphDatabase.driver(NEO4J_URL, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
    # Connect to Ollama/Gemma
    llm = OllamaLLM(model="gemma:7b", base_url=OLLAMA_HOST)
    # Initialize embeddings for FAISS
    embeddings = OllamaEmbeddings(model="gemma:7b", base_url=OLLAMA_HOST)
except Exception as e:
    print(f"Error initializing services: {e}")
    neo4j_driver = None
    llm = None
    embeddings = None

# FAISS setup with sample data
faiss_db = None

def initialize_faiss_db():
    """Initialize FAISS database with sample documents"""
    global faiss_db
    if embeddings is None:
        print("Cannot initialize FAISS: embeddings not available")
        return
    
    try:
        # Sample documents for the knowledge base
        sample_documents = [
            "Artificial Intelligence (AI) is a branch of computer science that aims to create intelligent machines capable of performing tasks that typically require human intelligence.",
            "Machine Learning is a subset of AI that focuses on algorithms that can learn and improve from experience without being explicitly programmed.",
            "Neural Networks are computing systems inspired by biological neural networks. They consist of interconnected nodes (neurons) that process information.",
            "Deep Learning is a subset of machine learning that uses neural networks with multiple layers to model and understand complex patterns in data.",
            "Natural Language Processing (NLP) is a field of AI that focuses on the interaction between computers and human language, enabling machines to understand and generate text.",
            "Computer Vision is an AI field that enables machines to interpret and understand visual information from the world, such as images and videos.",
            "Neo4j is a graph database management system that uses graph structures with nodes, edges, and properties to represent and store data.",
            "FAISS (Facebook AI Similarity Search) is a library for efficient similarity search and clustering of dense vectors, commonly used in AI applications.",
            "LangChain is a framework for developing applications powered by language models, providing tools for chaining together different AI components.",
            "Ollama is a platform that allows you to run large language models locally on your machine, supporting various models like Gemma, Llama, and Mistral."
        ]
        
        # Create Document objects
        docs = [Document(page_content=text, metadata={"source": f"doc_{i}"}) for i, text in enumerate(sample_documents)]
        
        # Create FAISS index from documents
        faiss_db = FAISS.from_documents(docs, embeddings)
        print("FAISS database initialized successfully with sample documents")
        
    except Exception as e:
        print(f"Error initializing FAISS database: {e}")
        faiss_db = None

@app.on_event("startup")
async def startup_event():
    # Model is already pulled in the ollama container
    print("App starting up...")
    # Initialize FAISS database with sample data
    initialize_faiss_db()

@app.get("/health")
async def health_check():
    neo4j_status = "unhealthy"
    ollama_status = "unhealthy"

    # Check Neo4j connection
    if neo4j_driver:
        try:
            neo4j_driver.verify_connectivity()
            neo4j_status = "healthy"
        except Exception:
            pass

    # Check Ollama connection
    if llm:
        try:
            llm.invoke("What is the capital of France?")
            ollama_status = "healthy"
        except Exception as e:
            ollama_status = f"unhealthy: {str(e)}"

    return {
        "neo4j": neo4j_status,
        "gemma": ollama_status,
        "app": "healthy"
    }

@app.get("/query")
async def query_system(text: str):
    if not all([neo4j_driver, llm]):
        return {"error": "Core services not initialized. Check health endpoint."}

    # Search FAISS for related documents
    faiss_results = []
    if faiss_db:
        try:
            # Search for top 3 most relevant documents
            docs = faiss_db.similarity_search(text, k=3)
            faiss_results = [{"content": doc.page_content, "source": doc.metadata.get("source", "unknown")} for doc in docs]
        except Exception as e:
            print(f"FAISS search error: {e}")

    # Query Neo4j for contextual graph data
    neo4j_data = []
    if neo4j_driver:
        try:
            cypher_query = f"MATCH (n) WHERE n.name CONTAINS '{text}' RETURN n LIMIT 5"
            with neo4j_driver.session() as session:
                neo4j_results = session.run(cypher_query)
                neo4j_data = [record["n"]._properties for record in neo4j_results]
        except Exception as e:
            print(f"Neo4j query error: {e}")

    # Combine results and generate a final response with Gemma
    context_parts = []
    if faiss_results:
        context_parts.append(f"Relevant documents: {[doc['content'] for doc in faiss_results]}")
    if neo4j_data:
        context_parts.append(f"Graph data: {neo4j_data}")
    
    combined_context = f"Context: {' '.join(context_parts)}\n\nUser question: {text}\n\nPlease provide a helpful answer based on the context above."
    
    try:
        response = llm.invoke(combined_context)
    except Exception as e:
        response = f"Error generating response: {str(e)}"

    return {
        "response": response, 
        "faiss_results": faiss_results,
        "neo4j_data": neo4j_data,
        "query": text
    }

@app.get("/examples")
async def get_example_queries():
    """Return example queries that work well with the prepopulated FAISS database"""
    return {
        "example_queries": [
            "What is artificial intelligence?",
            "Tell me about machine learning",
            "How do neural networks work?",
            "What is deep learning?",
            "Explain natural language processing",
            "What is computer vision?",
            "How does Neo4j work?",
            "What is FAISS used for?",
            "Explain LangChain framework",
            "What is Ollama platform?"
        ],
        "sample_urls": [
            "http://app_service:8000/query?text=What is artificial intelligence?",
            "http://app_service:8000/query?text=Tell me about machine learning",
            "http://app_service:8000/query?text=How do neural networks work?",
            "http://app_service:8000/query?text=What is deep learning?",
            "http://app_service:8000/query?text=Explain natural language processing"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    # Initialize FAISS database if running directly
    initialize_faiss_db()
    uvicorn.run(app, host="0.0.0.0", port=8000)
