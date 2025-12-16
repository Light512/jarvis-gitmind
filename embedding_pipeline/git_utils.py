import subprocess

def _run_git(cmd):
    return subprocess.check_output(
        ["git"] + cmd, stderr=subprocess.DEVNULL, text=True
    ).strip()

def is_git_repo():
    try:
        _run_git(["rev-parse", "--is-inside-work-tree"])
        return True
    except subprocess.CalledProcessError:
        return False

def has_commits():
    try:
        _run_git(["rev-parse", "HEAD"])
        return True
    except subprocess.CalledProcessError:
        return False

def get_latest_commit():
    if not has_commits():
        return None
    return _run_git(["rev-parse", "HEAD"])

def get_changed_files():
    # No commits yet → nothing to diff
    if not has_commits():
        return []

    # Only one commit → diff against empty tree
    try:
        base = _run_git(["rev-parse", "HEAD~1"])
        diff_cmd = ["diff", "--name-only", base, "HEAD"]
    except subprocess.CalledProcessError:
        diff_cmd = ["show", "--name-only", "--pretty=", "HEAD"]

    out = _run_git(diff_cmd)
    return [f for f in out.splitlines() if f.endswith(".py")]
