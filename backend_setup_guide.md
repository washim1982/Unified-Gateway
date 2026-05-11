# 🚀 Guide: Using vLLM and llama.cpp with Gemma-4

This guide explains how to set up and run alternative inference engines within your Unified Local AI Gateway.

## 1. Using llama.cpp (Best for CPU & Low Memory)
llama.cpp uses the **GGUF** format. It is extremely efficient and works on almost any hardware.

### 📥 Download Steps
1. Go to [Hugging Face](https://huggingface.co/models?search=gguf).
2. Search for a model like `Llama-3-8B-GGUF` or `Mistral-7B-v0.3-GGUF`.
3. Download a `.gguf` file (Q4_K_M is the recommended balance of speed and quality).
4. Move the file to: `c:\Users\shahl\workspace\python\Unified\shared\models\gguf\`

### 🏃 Running llama.cpp
1. Start the server (using the pre-compiled binary in your `engines/` folder):
   ```powershell
   ./engines/llama-server.exe -m shared/models/gguf/llama3.gguf --port 8080
   ```
2. Open **Gemma-4 Desktop Settings**.
3. Select **Framework: llama.cpp**.
4. The gateway will now route all traffic to port 8080.

---

## 2. Using vLLM (Best for RTX 5090 / Multi-GPU)
vLLM is a high-performance engine that uses **Safetensors** (standard Hugging Face format).

### 📥 Download Steps
1. Use `git clone` or the Hugging Face CLI to download a full model repository.
   ```powershell
   git clone https://huggingface.co/meta-llama/Meta-Llama-3-8B
   ```
2. Move the entire folder to: `c:\Users\shahl\workspace\python\Unified\shared\models\safetensors\`

### 🏃 Running vLLM
1. vLLM is typically run via Python or Docker. On Windows with your RTX 5090:
   ```powershell
   python -m vllm.entrypoints.openai.api_server --model shared/models/safetensors/Meta-Llama-3-8B --port 8000
   ```
2. Open **Gemma-4 Desktop Settings**.
3. Select **Framework: vLLM**.
4. The gateway will now route all traffic to port 8000.

---

## 3. Comparison Table

| Feature | Ollama | llama.cpp | vLLM |
| :--- | :--- | :--- | :--- |
| **Setup Ease** | ⭐⭐⭐⭐⭐ (One command) | ⭐⭐⭐ (Needs GGUF file) | ⭐⭐ (Needs full HF repo) |
| **Performance** | ⭐⭐⭐⭐ | ⭐⭐⭐ (CPU optimized) | ⭐⭐⭐⭐⭐ (GPU Beast) |
| **Model Format** | Managed | `.gguf` | `Safetensors` |
| **Best For** | Daily Chat / Coding | Laptop / Low VRAM | Production / High-end GPU |

## 🛠️ Pro Tip: Unified Alias
Regardless of which framework you run, you can always use the **`local-assistant`** model name in any app. The Gateway will automatically map that name to the best model currently loaded in your active framework.
