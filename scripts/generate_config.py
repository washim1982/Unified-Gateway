import yaml
import os
import json
import argparse

def is_port_in_use(port):
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

def generate_config(hw_info, output_path):
    # Logic to select backend
    # Preference: Running Ollama -> Running vLLM -> Hardware Preference
    
    ollama_running = is_port_in_use(11434)
    vllm_running = is_port_in_use(8000)
    
    nvidia_gpus = hw_info.get('nvidia_gpus', [])
    has_cuda = len(nvidia_gpus) > 0
    total_vram = sum(gpu['vram_mb'] for gpu in nvidia_gpus) if has_cuda else 0
    is_apple = hw_info.get('apple_silicon') is not None
    
    if ollama_running:
        selected_backend = "ollama"
    elif vllm_running:
        selected_backend = "vllm"
    elif has_cuda:
        if total_vram >= 16000:
            selected_backend = "vllm"
        else:
            selected_backend = "ollama"
    elif is_apple:
        selected_backend = "ollama"
    else:
        selected_backend = "llama.cpp"
    
    # Save a simple runtime state for the gateway
    runtime_info = {
        "backend": selected_backend,
        "hw_detected": True
    }
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(runtime_info, f, indent=2)
    
    return selected_backend

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--hw-json', required=True)
    parser.add_argument('--template', required=False) # Keep for compatibility but ignore
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    
    with open(args.hw_json, 'r') as f:
        hw_info = json.load(f)
    
    backend = generate_config(hw_info, args.output)
    print(backend)
