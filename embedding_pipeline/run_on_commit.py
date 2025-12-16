from pathlib import Path
from config import REPO_ROOT
from git_utils import (
    is_git_repo,
    has_commits,
    get_latest_commit,
    get_changed_files,
)
from ast_chunker import extract_chunks
from vector_store import update_vectors

def main():
    if not is_git_repo():
        print("Not a git repository. Skipping embedding.")
        return

    commit = get_latest_commit()

    # First commit: embed all files
    if not has_commits():
        print("No commits yet. Nothing to embed.")
        return

    changed_files = get_changed_files()

    if not changed_files:
        print("No code changes detected.")
        return

    for f in changed_files:
        path = REPO_ROOT / f
        if not path.exists():
            continue

        chunks = extract_chunks(path)
        update_vectors(chunks, f, commit)

    print("Embedding update complete.")

if __name__ == "__main__":
    main()
