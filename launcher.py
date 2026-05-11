import subprocess
import os
import sys
import time
import json
import signal
import argparse

# Constants
LITELLM_PORT = 4000
SCRIPTS_DIR = "scripts"
CONFIG_DIR = "config"
RUNTIME_DIR = "runtime"

def kill_process_on_port(port):
    if sys.platform == "win32":
        try:
            output = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
            for line in output.strip().split('\n'):
                if "LISTENING" in line:
                    pid = line.strip().split()[-1]
                    print(f"Cleaning up stale process {pid} on port {port}...")
                    subprocess.run(f"taskkill /F /PID {pid}", shell=True, capture_output=True)
        except:
            pass
    else:
        try:
            subprocess.run(f"fuser -k {port}/tcp", shell=True, capture_output=True)
        except:
            pass

def is_port_in_use(port):
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        return s.connect_ex(('localhost', port)) == 0

def run_script(script_name, *args):
    cmd = [sys.executable, os.path.join(SCRIPTS_DIR, script_name)] + list(args)
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error running {script_name}: {result.stderr}")
        return None
    return result.stdout.strip()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--backend', choices=['ollama', 'vllm', 'llama_cpp'], default=None,
                        help='Force a specific backend instead of auto-detecting')
    args = parser.parse_args()
    
    print("--- Unified Local AI Gateway Starting ---")
    
    # 0. Cleanup
    kill_process_on_port(LITELLM_PORT)
    
    # 1. Detect Hardware
    print("[1/4] Detecting Hardware...")
    hw_json_path = os.path.join(RUNTIME_DIR, "state", "hardware.json")
    hw_info = run_script("detect_hardware.py")
    if not hw_info:
        print("CRITICAL: Hardware detection failed.")
        sys.exit(1)
        
    with open(hw_json_path, 'w') as f:
        f.write(hw_info)
    
    # 2. Select Backend & Generate Config
    print("[2/4] Orchestrating Backend...")
    template_path = os.path.join(CONFIG_DIR, "config.template.yaml")
    output_config_path = os.path.join(CONFIG_DIR, "runtime", "generated_config.yaml")
    
    backend = run_script("generate_config.py", "--hw-json", hw_json_path, "--template", template_path, "--output", output_config_path)
    if not backend:
        print("CRITICAL: Configuration generation failed.")
        sys.exit(1)
    
    # Allow CLI override
    if args.backend:
        backend = args.backend.replace('_', '.')
        print(f"Backend FORCED to: {backend.upper()}")
    else:
        backend = backend.lower()
        print(f"Auto-detected Backend: {backend.upper()}")
    
    # Also try to start llama.cpp in background if binary + models exist
    # This allows switching from the UI without restarting
    llama_proc = None
    gguf_dir = os.path.abspath(os.path.join("shared", "models", "gguf"))
    abs_binary_path = os.path.abspath(os.path.join("engines", "llama_cpp", "llama-server.exe"))
    if os.path.exists(abs_binary_path) and os.path.isdir(gguf_dir):
        gguf_models = [f for f in os.listdir(gguf_dir) if f.endswith(".gguf")]
        if gguf_models and not is_port_in_use(8080):
            abs_model = os.path.join(gguf_dir, gguf_models[0])
            log_dir = os.path.abspath(os.path.join(RUNTIME_DIR, "logs"))
            os.makedirs(log_dir, exist_ok=True)
            engine_log = open(os.path.join(log_dir, "engine.log"), "w")
            binary_dir = os.path.dirname(abs_binary_path)
            print(f"[EXTRA] Starting llama.cpp in background with {gguf_models[0]}...")
            llama_proc = subprocess.Popen(
                [abs_binary_path, "-m", abs_model, "--port", "8080", "--n-gpu-layers", "99"],
                stdout=engine_log, stderr=subprocess.STDOUT,
                cwd=binary_dir, creationflags=subprocess.CREATE_NO_WINDOW
            )
    
    # 3. Map backend to URL
    backend_url_map = {
        "vllm": "http://localhost:8000",
        "ollama": "http://localhost:11434",
        "llama.cpp": "http://localhost:8080"
    }
    backend_url = backend_url_map.get(backend, "http://localhost:11434")
    print(f"[3/4] Primary backend: {backend.upper()} @ {backend_url}")
    
    # 4. Start Custom Gateway
    print(f"[4/4] Starting Custom Gateway on port {LITELLM_PORT}...")
    
    gateway_env = os.environ.copy()
    gateway_env["BACKEND_URL"] = backend_url
    gateway_env["BACKEND_TYPE"] = backend
    gateway_env["PORT"] = str(LITELLM_PORT)
    gateway_env["RUNTIME_DIR"] = os.path.abspath(RUNTIME_DIR)
    
    gateway_cmd = [
        sys.executable, "gateway.py"
    ]
    
    try:
        proxy_proc = subprocess.Popen(gateway_cmd, env=gateway_env)
        
        # Monitor Loop
        print("--- Gateway is UP ---")
        print(f"API Endpoint: http://localhost:{LITELLM_PORT}/v1")
        print(f"Routing to: {backend.upper()} @ {backend_url}")
        
        while True:
            time.sleep(10)
            if proxy_proc.poll() is not None:
                print("CRITICAL: Gateway process died. Restarting...")
                proxy_proc = subprocess.Popen(gateway_cmd, env=gateway_env)
            
    except KeyboardInterrupt:
        print("\nShutting down...")
        proxy_proc.terminate()
        sys.exit(0)

if __name__ == "__main__":
    main()
