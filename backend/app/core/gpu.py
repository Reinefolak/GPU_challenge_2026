import time
import os
import platform

def get_hardware_info():
    """
    Detects hardware capabilities strictly without simulating GPU acceleration.
    Returns device name, CUDA availability, GPU memory (if any), and driver info.
    """
    info = {
        "platform": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "python_version": platform.python_version(),
        "cuda_available": False,
        "device_type": "cpu",
        "device_name": platform.processor() or "CPU x86_64",
        "device_count": 0,
        "gpu_details": [],
        "note": "Exécution sur CPU. Aucun GPU NVIDIA CUDA compatible détecté sur cette machine."
    }

    try:
        import torch
        info["torch_version"] = torch.__version__
        if torch.cuda.is_available():
            info["cuda_available"] = True
            info["device_type"] = "cuda"
            info["device_count"] = torch.cuda.device_count()
            info["device_name"] = torch.cuda.get_device_name(0)
            gpus = []
            for i in range(torch.cuda.device_count()):
                mem = torch.cuda.get_device_properties(i).total_memory / (1024 ** 3)
                gpus.append({
                    "index": i,
                    "name": torch.cuda.get_device_name(i),
                    "total_memory_gb": round(mem, 2)
                })
            info["gpu_details"] = gpus
            info["note"] = f"Accélération matérielle NVIDIA CUDA active ({info['device_name']})."
        else:
            info["note"] = "Accélération CUDA non disponible. Exécution en mode CPU natif optimisé (PyTorch CPU)."
    except ImportError:
        info["torch_version"] = "Non installé"
        info["note"] = "PyTorch non disponible dans l'environnement."

    return info

def get_torch_device():
    """
    Returns appropriate torch.device (cuda:0 or cpu).
    """
    try:
        import torch
        if torch.cuda.is_available():
            return torch.device("cuda:0")
        return torch.device("cpu")
    except ImportError:
        return "cpu"

class ExecutionTimer:
    """Utility to measure execution and inference time precisely"""
    def __init__(self, stage_name="operation"):
        self.stage_name = stage_name
        self.start_time = None
        self.elapsed_ms = 0.0

    def __enter__(self):
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.elapsed_ms = round((time.perf_counter() - self.start_time) * 1000, 2)
