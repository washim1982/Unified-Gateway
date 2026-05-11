# Unified Local AI Gateway

A robust, portable, hardware-aware local AI infrastructure layer that enables any application to access multiple local AI inference backends through a single stable OpenAI-compatible API endpoint.

## 🚀 Quick Start

### Windows
1. Double-click `bin/windows/start.bat`
2. Connect your application to `http://localhost:4000/v1`

### Linux / macOS
1. Run `bash bin/linux/start.sh`
2. Connect your application to `http://localhost:4000/v1`

## 🏗️ Architecture

- **LiteLLM Proxy Gateway**: The central abstraction layer providing the OpenAI API.
- **Dynamic Backend Router**: Automatically detects your hardware and chooses the best engine:
  - **vLLM**: Prioritized for NVIDIA GPUs with >16GB VRAM.
  - **Ollama**: Consumer GPUs and Apple Silicon.
  - **llama.cpp**: CPU-only or low-memory environments.

## 📂 Folder Structure

- `bin/`: Platform-specific startup and installation scripts.
- `config/`: Configuration templates and generated runtime configs.
- `engines/`: Storage for backend binaries.
- `shared/`: Shared model storage, cache, and logs (exFAT compatible).
- `scripts/`: Hardware detection, health checks, and orchestration logic.

## 🐍 Integration Example (Python)

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:4000/v1",
    api_key="sk-1234"
)

response = client.chat.completions.create(
    model="local-assistant",
    messages=[{"role": "user", "content": "Explain quantum entanglement like I'm five."}]
)

print(response.choices[0].message.content)
```

## 🛠️ Requirements

- Python 3.10+
- (Optional) Docker & Docker Compose
- (Optional) NVIDIA Container Toolkit for GPU support in Docker
