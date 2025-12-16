import json
import hashlib
from pathlib import Path

import faiss
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
from langchain_community.docstore.in_memory import InMemoryDocstore

from config import FAISS_DIR, STATE_FILE
from embedder import embeddings


def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


def save_state(state: dict):
    STATE_FILE.parent.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2))


def load_faiss():
    if FAISS_DIR.exists():
        return FAISS.load_local(
            FAISS_DIR,
            embeddings,
            allow_dangerous_deserialization=True,
        )

    # Create EMPTY FAISS index safely
    dim = len(embeddings.embed_query("dimension_probe"))
    index = faiss.IndexFlatIP(dim)

    return FAISS(
        embedding_function=embeddings,
        index=index,
        docstore=InMemoryDocstore({}),
        index_to_docstore_id={},
    )


def update_vectors(chunks, file_path, commit):
    if not chunks:
        return  # nothing to do

    db = load_faiss()
    state = load_state()

    for ch in chunks:
        chunk_id = f"{file_path}::{ch['symbol']}"
        content_hash = hash_text(ch["code"])

        # unchanged → skip
        if state.get(chunk_id) == content_hash:
            continue

        # changed → delete old vector
        if chunk_id in state:
            db.delete([chunk_id])

        doc = Document(
            page_content=ch["code"],
            metadata={
                "chunk_id": chunk_id,
                "file": str(file_path),
                "symbol": ch["symbol"],
                "commit": commit,
            },
        )

        db.add_documents([doc], ids=[chunk_id])
        state[chunk_id] = content_hash

    db.save_local(FAISS_DIR)
    save_state(state)
