from pathlib import Path

import pytest

code = pytest.main([str(Path(__file__).resolve().parent), "-v"])
print("Code de sortie :", code)