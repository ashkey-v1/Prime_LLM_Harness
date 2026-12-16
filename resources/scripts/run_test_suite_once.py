from pathlib import Path
import importlib.util
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
TEST_DIR = ROOT / "resources" / "tests"
suite = unittest.TestSuite()
loaded = []
for index, path in enumerate(sorted(TEST_DIR.glob("test_*.py"))):
    name = f"prime_suite_test_{index}_{path.stem}"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load test module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
    loaded.append(path.name)

print("Loaded test modules:", len(loaded))
print("\n".join(loaded))
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
