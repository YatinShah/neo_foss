# app/app.py
import os
from fastapi import FastAPI
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaLLM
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
except Exception as e:
    print(f"Error initializing services: {e}")
    neo4j_driver = None
    llm = None

# FAISS setup (simplified for example)
faiss_db = None

@app.on_event("startup")
async def startup_event():
    # Model is already pulled in the ollama container
    print("App starting up...")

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
    if not all([neo4j_driver, llm, faiss_db]):
        return {"error": "Services not fully initialized. Check health endpoint."}

    # Example: Search FAISS for related documents
    # Note: A real implementation would need a mechanism to populate FAISS with embeddings.
    # We will simulate this for the example.
    # faiss_results = faiss_db.search(llm.embed_text(text))

    # Example: Query Neo4j for contextual graph data
    cypher_query = f"MATCH (n) WHERE n.name CONTAINS '{text}' RETURN n LIMIT 5"
    with neo4j_driver.session() as session:
        neo4j_results = session.run(cypher_query)
        neo4j_data = [record["n"]._properties for record in neo4j_results]

    # Combine results and generate a final response with Gemma
    combined_context = f"Neo4j data: {neo4j_data}\nUser query: {text}"
    response = llm.invoke(combined_context)

    return {"response": response, "neo4j_data": neo4j_data}

if __name__ == "__main__":
    import uvicorn
    # In a real-world scenario, you would populate the FAISS index here.
    # For this example, we leave faiss_db as None and skip FAISS-related logic.
    uvicorn.run(app, host="0.0.0.0", port=8000)
