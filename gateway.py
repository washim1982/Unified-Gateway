from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx
import json
import os
import uvicorn
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gateway")

app = FastAPI(title="Unified Local AI Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration (defaults to auto-detected)
RUNTIME_DIR = os.getenv("RUNTIME_DIR", "runtime")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:11434")
BACKEND_TYPE = os.getenv("BACKEND_TYPE", "ollama") # ollama, vllm, llama_cpp
PREFERRED_MODEL = os.getenv("PREFERRED_MODEL", "local-assistant")

client = httpx.AsyncClient(base_url=BACKEND_URL, timeout=300.0)

def is_backend_alive():
    import socket
    try:
        from urllib.parse import urlparse
        url = urlparse(BACKEND_URL)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1.0)
            return s.connect_ex((url.hostname, url.port)) == 0
    except:
        return False

@app.get("/v1/internal/logs")
async def get_logs():
    log_path = os.path.join(RUNTIME_DIR, "logs", "engine.log")
    if os.path.exists(log_path):
        try:
            with open(log_path, "r") as f:
                lines = f.readlines()
                return {"logs": "".join(lines[-50:])}
        except:
            return {"logs": "Error reading logs."}
    return {"logs": "No engine logs found."}

@app.get("/v1/internal/config")
async def get_config():
    return {
        "backend_url": BACKEND_URL,
        "backend_type": BACKEND_TYPE,
        "preferred_model": PREFERRED_MODEL,
        "backend_ready": is_backend_alive()
    }

@app.post("/v1/internal/config")
async def update_config(request: Request):
    global BACKEND_URL, BACKEND_TYPE, PREFERRED_MODEL, client
    data = await request.json()
    
    if "backend_type" in data:
        BACKEND_TYPE = data["backend_type"]
        # Update URL based on type if not provided
        if "backend_url" not in data:
            port_map = {"ollama": 11434, "vllm": 8000, "llama_cpp": 8080}
            BACKEND_URL = f"http://localhost:{port_map.get(BACKEND_TYPE, 11434)}"
    
    if "backend_url" in data:
        BACKEND_URL = data["backend_url"]
        
    if "preferred_model" in data:
        PREFERRED_MODEL = data["preferred_model"]
        
    # Re-initialize client
    await client.aclose()
    client = httpx.AsyncClient(base_url=BACKEND_URL, timeout=300.0)
    return {"status": "success", "config": await get_config()}

@app.get("/v1/models")
async def list_models():
    """Aggregate models from the active backend."""
    try:
        if BACKEND_TYPE == "ollama":
            resp = await client.get("/api/tags")
            ollama_models = resp.json().get("models", [])
            return {
                "object": "list",
                "data": [
                    {"id": m["name"], "object": "model", "owned_by": "ollama"} 
                    for m in ollama_models
                ] + [{"id": "local-assistant", "object": "model", "owned_by": "unified"}]
            }
    except:
        pass
    
    return {
        "object": "list",
        "data": [{"id": "local-assistant", "object": "model", "owned_by": "unified"}]
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body = await request.json()
    
    # Dynamic model mapping
    requested_model = body.get("model")
    
    if BACKEND_TYPE == "ollama":
        # Get available models from Ollama
        try:
            tags_resp = await client.get("/api/tags")
            available_models = [m["name"] for m in tags_resp.json().get("models", [])]
            
            # If the user requested a specific model (not 'local-assistant'), use it if available
            if requested_model != "local-assistant" and requested_model in available_models:
                body["model"] = requested_model
            else:
                # Use the user-configured preferred model if available
                if PREFERRED_MODEL in available_models:
                    body["model"] = PREFERRED_MODEL
                else:
                    # Fallback to hardcoded preference list
                    for pref in ["gemma4:latest", "llama3.1:8b", "mistral:latest"]:
                        if pref in available_models:
                            body["model"] = pref
                            break
                    else:
                        body["model"] = available_models[0]
        except:
            body["model"] = "llama3" # Fallback
    elif BACKEND_TYPE == "vllm":
        body["model"] = "openai/mistral"
    elif BACKEND_TYPE == "llama_cpp":
        body["model"] = "phi-3"

    is_stream = body.get("stream", False)
    
    # Proxy the request to the backend
    if BACKEND_TYPE == "ollama":
        # Ollama has its own chat completions endpoint or supports OpenAI-style on newer versions
        # We'll use the OpenAI-style endpoint if available
        target_url = f"{BACKEND_URL}/v1/chat/completions"
    else:
        target_url = f"{BACKEND_URL}/v1/chat/completions"

    if is_stream:
        return await proxy_stream(target_url, body)
    else:
        return await proxy_json(target_url, body)

async def proxy_json(url, body):
    try:
        resp = await client.post(url, json=body)
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPStatusError as e:
        logger.error(f"Backend returned error: {e.response.status_code} - {e.response.text}")
        raise HTTPException(status_code=500, detail=f"Backend Error ({e.response.status_code}): {e.response.text}")
    except Exception as e:
        logger.error(f"Proxy connection failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to connect to backend at {url}. Is it running?")

async def proxy_stream(url, body):
    async def stream_generator():
        try:
            async with client.stream("POST", url, json=body) as resp:
                if resp.status_code != 200:
                    error_text = await resp.aread()
                    yield f'data: {{"error": "Backend Error {resp.status_code}: {error_text.decode()}"}}\n\n'
                    return
                async for line in resp.aiter_lines():
                    if line:
                        yield f"{line}\n\n"
        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            yield f'data: {{"error": "Connection to backend failed."}}\n\n'

    return StreamingResponse(stream_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 4000))
    logger.info(f"Starting Custom Gateway on port {port} targeting {BACKEND_TYPE} @ {BACKEND_URL}")
    uvicorn.run(app, host="0.0.0.0", port=port)
