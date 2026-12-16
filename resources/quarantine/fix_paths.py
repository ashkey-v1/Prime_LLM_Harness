from pathlib import Path

p = Path(r"D:\Recieve\project_ava\prime_core.py")
s = p.read_text(encoding="utf-8")
bad = r'''if _memory_setting.parts and _memory_setting.parts[0].lower() == "data":\n        _memory_setting = PROJECT_DIR / "capabilities" / "data" / Path(*_memory_setting.parts[1:])\n    else:\n        _memory_setting = PROJECT_DIR / _memory_setting'''
good = '''if _memory_setting.parts and _memory_setting.parts[0].lower() == "data":
        _memory_setting = PROJECT_DIR / "capabilities" / "data" / Path(*_memory_setting.parts[1:])
    else:
        _memory_setting = PROJECT_DIR / _memory_setting'''
if bad in s:
    s = s.replace(bad, good)
p.write_text(s, encoding="utf-8")

p = Path(r"D:\Recieve\project_ava\interface\voice.py")
s = p.read_text(encoding="utf-8")
bad = r'''project_root = Path(__file__).resolve().parents[1]\n            if model_setting.parts and model_setting.parts[0].lower() == "models":\n                model_setting = project_root / "resources" / "models" / Path(*model_setting.parts[1:])\n            else:\n                model_setting = project_root / model_setting'''
good = '''project_root = Path(__file__).resolve().parents[1]
            if model_setting.parts and model_setting.parts[0].lower() == "models":
                model_setting = project_root / "resources" / "models" / Path(*model_setting.parts[1:])
            else:
                model_setting = project_root / model_setting'''
if bad in s:
    s = s.replace(bad, good)
p.write_text(s, encoding="utf-8")

p = Path(r"D:\Recieve\project_ava\capabilities\scripts\prime_diagnostics.py")
s = p.read_text(encoding="utf-8")
old = '''    piper_model = prime_core.PROJECT_DIR / os.getenv(
        "PRIME_PIPER_MODEL", "resources/models/tts/en_US-danny-low.onnx"
    )'''
new = '''    piper_setting = Path(os.getenv(
        "PRIME_PIPER_MODEL", "resources/models/tts/en_US-danny-low.onnx"
    )).expanduser()
    if not piper_setting.is_absolute() and piper_setting.parts and piper_setting.parts[0].lower() == "models":
        piper_model = prime_core.PROJECT_DIR / "resources" / "models" / Path(*piper_setting.parts[1:])
    else:
        piper_model = piper_setting if piper_setting.is_absolute() else prime_core.PROJECT_DIR / piper_setting'''
if old in s:
    s = s.replace(old, new)
p.write_text(s, encoding="utf-8")
print("PATH_COMPATIBILITY_PATCHED")
