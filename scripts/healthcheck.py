import requests
import sys
import time

def check_backend(url, timeout=5):
    try:
        # Generic health check: many backends support /health or /api/tags (ollama) or /v1/models
        response = requests.get(f"{url}/v1/models", timeout=timeout)
        if response.status_code == 200:
            return True
    except:
        pass
    
    try:
        # Ollama specific check
        response = requests.get(f"{url}/api/tags", timeout=timeout)
        if response.status_code == 200:
            return True
    except:
        pass
        
    return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: healthcheck.py <backend_url>")
        sys.exit(1)
        
    url = sys.argv[1]
    is_healthy = check_backend(url)
    if is_healthy:
        print("HEALTHY")
        sys.exit(0)
    else:
        print("UNHEALTHY")
        sys.exit(1)
