# Agent AI - Multi-Service AI Application

An AI-powered application integrating Neo4j graph database, Ollama LLM (Gemma), and FAISS vector search with LangChain.

## References
- [Article: Building 17 Agentic AI Patterns](https://levelup.gitconnected.com/building-17-agentic-ai-patterns-and-their-role-in-large-scale-ai-systems-f4915b5615ce)
- [Original Git Repo](https://github.com/FareedKhan-dev/all-agentic-architectures)
- [Forked GitRepo](https://github.com/YatinShah/all-agentic-architectures)

## Architecture

This project consists of 4 containerized services:
- **Neo4j** (v5.15.0) - Graph database for storing relationships
- **Ollama** - Language model service running Gemma 7B
- **App** - FastAPI application integrating Neo4j, Ollama, and FAISS
- **Firefox** - Browser container for easy access to services

## Prerequisites

- Docker and Docker Compose installed
- At least **10GB RAM** available (Ollama/Gemma requires significant memory)
- At least **6 CPU cores** recommended
- Minimum **10GB free disk space** for model downloads
- `.env` file with Neo4j credentials:
  ```
  NEO4J_USERNAME=neo4j
  NEO4J_PASSWORD=your_password
  ```

## Build and Run

### 1. Start All Services

```bash
docker compose up
```

Or run in detached mode:
```bash
docker compose up -d
```

### 2. Initial Setup Time

**Total estimated time: 5-10 minutes** (first run only)

- **Neo4j**: ~10-20 seconds to start
- **Ollama**: ~5-8 minutes (downloads Gemma 7B model ~4.7GB)
- **App**: Starts after Neo4j and Ollama are healthy (~60 seconds delay)
- **Firefox**: ~5-10 seconds

**Note**: Subsequent starts are much faster (~30 seconds) as models/data are cached in `./data/` volumes.

### 3. Monitor Startup Progress

Watch logs to see startup progress:
```bash
docker compose logs -f
```

Wait for these messages:
- Neo4j: `Started.`
- Ollama: `Model pulled successfully`
- App: Service starts after dependencies are healthy

## Accessing Services

### Option 1: Direct Access (Host Machine)

From your host machine browser:
- **Firefox Container**: http://localhost:5800
- **Neo4j Browser**: http://localhost:7474
- **App API**: http://localhost:8000

### Option 2: Via Firefox Container (Recommended for Internal Network)

1. Open Firefox container in browser: http://localhost:5800
2. Inside Firefox container, access services using container names:
   - **Neo4j Browser**: http://neo4j_db:7474/browser/
   - **App API**: http://app_service:8000/

## Service URLs and Endpoints

### Neo4j Database

- **URL**: http://localhost:7474 (host) or http://neo4j_db:7474 (container network)
- **Bolt Connection**: `neo4j://neo4j_db:7687`
- **Credentials**: Use values from `.env` file
- **Default**: username=`neo4j`, password=`your_password`

### Application API

Base URL: http://localhost:8000 (host) or http://app_service:8000 (container)

**Available Endpoints:**

- **Health Check**: `/health`
  - Example: http://localhost:8000/health
  
- **Example Queries**: `/examples`
  - Shows sample queries for the AI knowledge base
  - Example: http://localhost:8000/examples
  
- **Query Endpoint**: `/query?text=<your_question>`
  - Performs semantic search using FAISS and generates responses with Gemma
  - Format: `http://localhost:8000/query?text=<your_question>`
  
**Example Queries:**
- http://localhost:8000/query?text=What%20is%20artificial%20intelligence?
- http://localhost:8000/query?text=Tell%20me%20about%20machine%20learning
- http://localhost:8000/query?text=How%20do%20neural%20networks%20work?
- http://localhost:8000/query?text=What%20is%20deep%20learning?
- http://localhost:8000/query?text=Explain%20natural%20language%20processing
- http://localhost:8000/query?text=What%20is%20FAISS%20used%20for?
- http://localhost:8000/query?text=How%20does%20Neo4j%20work?

### Ollama Service

- **URL**: http://localhost:11434 (host) or http://ollama_model:11434 (container)
- **Model**: Gemma 7B
- **Test**: `curl http://localhost:11434/api/tags`

## Troubleshooting

### Gemma Model Not Loading

If Ollama shows unhealthy status:

1. Check Ollama logs:
   ```bash
   docker logs ollama_model
   ```

2. Manually pull the model:
   ```bash
   docker exec -it ollama_model ollama pull gemma:7b
   ```

3. Restart the container:
   ```bash
   docker compose restart ollama
   ```

### Service Won't Start

1. Check service status:
   ```bash
   docker compose ps
   ```

2. View logs for specific service:
   ```bash
   docker compose logs <service_name>
   ```
   (service_name: neo4j, ollama, app, or firefox)

3. Restart specific service:
   ```bash
   docker compose restart <service_name>
   ```

### Clean Reset

If you encounter persistent issues, perform a clean reset:

1. Stop all services:
   ```bash
   docker compose down
   ```

2. Remove all volumes and cached data:
   ```bash
   rm -rf ./data/neo4j ./data/ollama ./data/faiss
   ```

3. Clear Docker cache (optional):
   ```bash
   docker system prune -a
   ```
   See: [Clean Docker Cache Guide](https://depot.dev/blog/docker-clear-cache)

4. Restart services:
   ```bash
   docker compose up
   ```

### Resource Issues

If containers are crashing or performing poorly:

1. Ensure Docker has enough resources allocated (Docker Desktop Settings):
   - Memory: 10GB+ recommended
   - CPUs: 6+ cores recommended

2. Check system resources:
   ```bash
   docker stats
   ```

3. Adjust resource limits in `docker-compose.yml` if needed

## Data Persistence

All data is persisted in the `./data/` directory:
- `./data/neo4j/` - Neo4j database files
- `./data/ollama/` - Ollama models and cache
- `./data/faiss/` - FAISS vector index

## Stopping Services

```bash
# Stop services (preserves data)
docker compose stop

# Stop and remove containers (preserves data)
docker compose down

# Stop, remove containers, and delete volumes (DELETES ALL DATA)
docker compose down -v
```
**set following values in .env file at root folder**

NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=<aStrongpassword>
NEO4J_HOST=neo4j_db
NEO4J_PORT=7687