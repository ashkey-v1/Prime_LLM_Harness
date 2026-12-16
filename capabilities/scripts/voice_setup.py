"""Download and verify PRIME's Kokoro 82M INT8 model and voice pack."""
import hashlib
import os
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "models" / "tts"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
ASSETS = {
    "kokoro-v1.0.int8.onnx": {
        "sha256": "ae315a79b623f244700e4afb9246c46a26066782e049ba174bf3ba433970ee9c",
        "minimum_bytes": 100_000_000,
    },
    "voices-v1.0.bin": {
        "sha256": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
        "minimum_bytes": 25_000_000,
    },
}

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def download(name: str, metadata: dict) -> None:
    destination = MODEL_DIR / name
    if destination.exists():
        actual = sha256(destination)
        if actual == metadata["sha256"]:
            print(f"Verified: {destination} ({destination.stat().st_size:,} bytes)")
            return
        print(f"Existing file failed SHA-256 verification; replacing: {destination}")

    temporary = destination.with_suffix(destination.suffix + ".part")
    if temporary.exists():
        temporary.unlink()

    url = BASE + name
    request = urllib.request.Request(url, headers={"User-Agent": "PRIME-Kokoro-Setup/1.0"})
    print(f"Downloading {name} from the official Kokoro ONNX release...")
    try:
        with urllib.request.urlopen(request, timeout=60) as response, temporary.open("wb") as output:
            total = int(response.headers.get("Content-Length", "0"))
            received = 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
                received += len(chunk)
                if total:
                    print(f"\r  {received / 1_000_000:.1f}/{total / 1_000_000:.1f} MB", end="", flush=True)
        print()
        if temporary.stat().st_size < metadata["minimum_bytes"]:
            raise RuntimeError(f"Download too small: {temporary.stat().st_size:,} bytes")
        actual = sha256(temporary)
        if actual != metadata["sha256"]:
            raise RuntimeError(f"SHA-256 mismatch for {name}: {actual}")
        os.replace(temporary, destination)
        print(f"Verified and saved: {destination} ({destination.stat().st_size:,} bytes)")
    except Exception:
        if temporary.exists():
            temporary.unlink()
        raise

if __name__ == "__main__":
    for filename, details in ASSETS.items():
        download(filename, details)
    print("\nKokoro model and voice pack are verified. PRIME default voice: am_michael.")
