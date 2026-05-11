# 🏛️ Unified Local AI Gateway: Production Implementation Guide

This document provides the standard operating procedure for deploying and integrating the **Unified Local AI Gateway** into any application ecosystem.

## 1. Overview
The Unified Local AI Gateway is a hardware-aware orchestration layer that provides a single, stable **OpenAI-Compatible API** for multiple local inference backends (Ollama, vLLM, llama.cpp).

### Key Features:
- **Portability**: Completely self-contained; runs from any directory or external drive.
- **Hardware Agnostic**: Automatically detects and utilizes NVIDIA GPUs (RTX 5090 etc.), Apple Silicon, or CPUs.
- **Stable Alias**: Applications connect to a `local-assistant` model; the gateway maps this to the best available local model.

---

## 2. Quick-Start Deployment
To deploy the gateway on a new production workstation:

1. **Clone/Copy the Directory**: Transfer the `Unified/` folder to the target machine.
2. **Install Dependencies**: Run the platform-specific sync script:
   - **Windows**: `bin\windows\start.bat`
   - **Linux/macOS**: `bin/linux/start.sh`
3. **Verify Health**: Check the endpoint status:
   ```bash
   curl http://localhost:4000/v1/models
   ```

---

## 3. Application Integration

### 🐍 Python (using OpenAI SDK)
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:4000/v1",
    api_key="local-gateway" # Any string works
)

# Use 'local-assistant' to automatically get the best hardware-optimized model
response = client.chat.completions.create(
    model="local-assistant",
    messages=[{"role": "user", "content": "Analyze this data..."}],
    stream=True
)

for chunk in response:
    print(chunk.choices[0].delta.content or "", end="")
```

### 🟢 Node.js / TypeScript
```javascript
import OpenAI from 'openai';

const openai = new OpenAI({
  baseURL: 'http://localhost:4000/v1',
  apiKey: 'local-gateway',
});

async function main() {
  const completion = await openai.chat.completions.create({
    messages: [{ role: 'user', content: 'Say this is a test' }],
    model: 'local-assistant',
  });

  console.log(completion.choices[0]);
}
main();
```

---

## 4. Production Configuration

### Environment Variables
You can customize the gateway behavior via the `.env` file or system environment variables:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `PORT` | `4000` | The port the Unified Gateway listens on. |
| `BACKEND_TYPE` | `ollama` | Explicitly set `ollama`, `vllm`, or `llama_cpp`. |
| `PREFERRED_MODEL` | `gemma4:latest` | The model used for the `local-assistant` alias. |

### Folder Structure Management
- **`shared/models/`**: Place all your `.gguf` or Safetensors files here for cross-project accessibility.
- **`engines/`**: Store your binary executables (`llama-server.exe`, etc.) here to ensure the system is portable.

---

## 5. Maintenance & Monitoring

### Health Checks
The gateway includes a built-in health check endpoint:
- **URL**: `GET http://localhost:4000/v1/internal/config`
- **Output**: Returns the current active backend, model mapping, and connection status.

### Performance Optimization
1. **GPU Affinity**: Ensure NVIDIA drivers are updated to support CUDA 12+.
2. **Memory Locks**: For `llama.cpp`, ensure the system has enough RAM to lock the model (MLOCK) for zero-latency response.
3. **vLLM Paged Attention**: For production high-concurrency, use the vLLM backend to leverage PagedAttention.

---

## 6. Security Warning
> [!CAUTION]
> The Gateway is designed for **local use**. By default, it binds to `0.0.0.0` to allow local networking. If you expose Port 4000 to the public internet, ensure you implement an Nginx reverse proxy with Basic Auth or a VPN (Tailscale/ZeroTier).
