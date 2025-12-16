from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
FAISS_DIR = REPO_ROOT / "faiss_index"
STATE_FILE = FAISS_DIR / "chunk_state.json"

INCLUDE_EXT = {".py"}
EXCLUDE_DIRS = {"venv", ".git", "__pycache__", "node_modules"}

EMBED_MODEL = "thenlper/gte-small"
