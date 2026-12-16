"""Offline/online preflight checks for PRIME."""
import importlib.util
import json
import os
import shutil
import urllib.request
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import prime_core
from core.tool_catalog import TOOLS, get_implemented_tools


def check_endpoint():
    base = prime_core.LLAMA_SERVER_URL
    result = {"url": base, "health": "offline", "models": None}
    try:
        with urllib.request.urlopen(base + "/health", timeout=3) as response:
            result["health"] = "online" if response.status == 200 else f"http_{response.status}"
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result
    try:
        with urllib.request.urlopen(base + "/v1/models", timeout=3) as response:
            result["models"] = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        result["models_error"] = f"{type(exc).__name__}: {exc}"
    return result


def main():
    print("PRIME DIAGNOSTICS")
    print("Workspace:", prime_core.WORKSPACE_DIR)
    registered = set(prime_core.registry.names())
    implemented = {item["name"] for item in get_implemented_tools()}
    print("Registered tools:", len(registered))
    print("Implemented catalogue entries:", len(implemented), "/", len(TOOLS))
    missing = sorted(implemented - registered)
    extra = sorted(registered - implemented)
    print("Tool registry:", json.dumps({"missing_handlers": missing, "uncatalogued_handlers": extra}))
    print("Skills:", ", ".join(item["skill"] for item in prime_core.skills.catalogue()) or "none")
    print("LLAMA SERVER:", json.dumps(check_endpoint(), ensure_ascii=False))
    try:
        gpu = prime_core.capabilities.gpu_status()
    except Exception as exc:
        gpu = {"error": f"{type(exc).__name__}: {exc}"}
    print("GPU:", json.dumps(gpu, ensure_ascii=False))
    voice_packages = {
        name: bool(importlib.util.find_spec(name))
        for name in ("numpy", "sounddevice", "faster_whisper", "ctranslate2")
    }
    piper_setting = Path(os.getenv(
        "PRIME_PIPER_MODEL", "resources/models/tts/en_US-danny-low.onnx"
    )).expanduser()
    if not piper_setting.is_absolute() and piper_setting.parts and piper_setting.parts[0].lower() == "models":
        piper_model = prime_core.PROJECT_DIR / "resources" / "models" / Path(*piper_setting.parts[1:])
    else:
        piper_model = piper_setting if piper_setting.is_absolute() else prime_core.PROJECT_DIR / piper_setting
    print("Voice dependencies:", json.dumps(voice_packages))
    print("Piper executable:", shutil.which(os.getenv("PRIME_PIPER_EXECUTABLE", "piper")) or "missing")
    print("Piper model:", "present" if piper_model.is_file() else "missing")
    print("MCP: not configured / not used")
    print("Safety: system settings and system-file deletion prohibited")
    return 1 if missing or extra else 0


if __name__ == "__main__":
    raise SystemExit(main())
