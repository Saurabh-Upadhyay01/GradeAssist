import sys
from pathlib import Path

# Allow running both from repository root (`backend.main:app`)
# and directly from inside `backend/` (`main:app`, as used by Vercel Services).
_BACKEND_DIR = str(Path(__file__).resolve().parent)
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)
