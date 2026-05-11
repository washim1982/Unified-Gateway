import subprocess
import json
import platform
import os
import re

def get_nvidia_gpu_info():
    try:
        output = subprocess.check_output(['nvidia-smi', '--query-gpu=gpu_name,memory.total,compute_cap', '--format=csv,noheader,nounits'], encoding='utf-8')
        gpus = []
        for line in output.strip().split('\n'):
            name, memory, compute = line.split(', ')
            gpus.append({
                'name': name,
                'vram_mb': int(memory),
                'compute_capability': compute
            })
        return gpus
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []

def get_apple_silicon_info():
    if platform.system() != 'Darwin':
        return None
    try:
        output = subprocess.check_output(['sysctl', '-n', 'machdep.cpu.brand_string'], encoding='utf-8')
        if 'Apple' in output:
            # Basic detection, sysctl doesn't give VRAM easily but we know it's unified
            return {
                'name': output.strip(),
                'unified_memory': True
            }
    except:
        pass
    return None

def get_cpu_info():
    info = {
        'cores': os.cpu_count(),
        'avx2': False,
        'avx512': False,
        'ram_gb': 0
    }
    
    # Check RAM
    if platform.system() == 'Windows':
        try:
            output = subprocess.check_output(['wmic', 'ComputerSystem', 'get', 'TotalPhysicalMemory'], encoding='utf-8')
            info['ram_gb'] = int(output.split('\n')[1].strip()) // (1024**3)
        except:
            pass
    elif platform.system() == 'Linux':
        try:
            with open('/proc/meminfo', 'r') as f:
                mem = f.readline().split()[1]
                info['ram_gb'] = int(mem) // (1024**2)
        except:
            pass
    
    # Check AVX support (simplified check via flags)
    try:
        if platform.system() == 'Linux':
            with open('/proc/cpuinfo', 'r') as f:
                flags = f.read().lower()
                info['avx2'] = 'avx2' in flags
                info['avx512'] = 'avx512' in flags
        elif platform.system() == 'Windows':
            # Use coreinfo or similar, but for now fallback to standard detection
            # Python doesn't have a built-in for AVX flags without external libs
            pass
    except:
        pass
        
    return info

def detect_all():
    results = {
        'os': platform.system(),
        'arch': platform.machine(),
        'nvidia_gpus': get_nvidia_gpu_info(),
        'apple_silicon': get_apple_silicon_info(),
        'cpu': get_cpu_info()
    }
    return results

if __name__ == '__main__':
    print(json.dumps(detect_all(), indent=2))
