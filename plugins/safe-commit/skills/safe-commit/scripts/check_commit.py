"""커밋 전 점검: 커밋될 파일 중 민감 파일, 하드코딩된 비밀 값, 큰 파일, 무시 대상인데 추적 중인 파일을 찾는다.

사용법: python check_commit.py [저장소 경로]   (기본: 현재 폴더)
비밀 값은 앞 4글자만 보여 주고 나머지는 가린다.
"""
import fnmatch
import os
import re
import subprocess
import sys

SENSITIVE_NAMES = [
    ".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "id_rsa*", "credentials*.json",
    "service-account*.json", "secrets.*", "*.sqlite", "*.db",
]
SENSITIVE_DIRS = ["captured_images", "__pycache__", ".ipynb_checkpoints", "runs", "wandb", "venv", ".venv"]
LARGE_MODEL_EXT = [".pt", ".pth", ".onnx", ".ckpt", ".safetensors", ".h5", ".bin", ".zip"]
LARGE_BYTES = 50 * 1024 * 1024  # GitHub는 100MB부터 거부, 50MB부터 경고

SECRET_PATTERNS = [
    ("OpenAI/Anthropic 키", r"sk-(?:ant-)?[A-Za-z0-9_\-]{20,}"),
    ("Groq 키", r"gsk_[A-Za-z0-9]{20,}"),
    ("Hugging Face 토큰", r"hf_[A-Za-z0-9]{30,}"),
    ("GitHub 토큰", r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})"),
    ("AWS 액세스 키", r"AKIA[0-9A-Z]{16}"),
    ("Google API 키", r"AIza[0-9A-Za-z_\-]{35}"),
    ("Slack 토큰", r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("키·비밀번호 대입", r"(?i)(?:api[_-]?key|secret|token|password|passwd)\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"),
]


def git(repo, *args):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} 실패: {r.stderr.strip()}")
    return r.stdout


def changed_files(repo):
    """커밋 후보: 수정·추가·추적 안 된 파일 (삭제는 제외)."""
    out = git(repo, "status", "--porcelain=v1", "-uall", "-z").split("\0")
    files, i = [], 0
    while i < len(out):
        entry = out[i]
        i += 1
        if not entry:
            continue
        xy, path = entry[:2], entry[3:]
        if "R" in xy or "C" in xy:
            i += 1  # 다음 항목은 이전 이름
        if "D" in xy:
            continue
        files.append(path)
    return files


def mask(value):
    return value[:4] + "*" * 6


def scan_secrets(full_path):
    hits = []
    try:
        if os.path.getsize(full_path) > 2 * 1024 * 1024:
            return hits
        with open(full_path, encoding="utf-8", errors="ignore") as f:
            for no, line in enumerate(f, 1):
                for label, pat in SECRET_PATTERNS:
                    m = re.search(pat, line)
                    if m:
                        hits.append((no, label, mask(m.group(0))))
                        break
    except OSError:
        pass
    return hits


def main():
    # Windows에서 파이프로 실행하면 기본 cp949로 출력돼 한글이 깨진다
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    repo = sys.argv[1] if len(sys.argv) > 1 else "."
    root = git(repo, "rev-parse", "--show-toplevel").strip()
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
    files = changed_files(root)

    print(f"저장소: {root}\n브랜치: {branch}\n커밋 후보 파일: {len(files)}개")

    sensitive, large, secrets = [], [], []
    for rel in files:
        full = os.path.join(root, rel)
        name = os.path.basename(rel)
        parts = rel.replace("\\", "/").split("/")
        if any(fnmatch.fnmatch(name, p) for p in SENSITIVE_NAMES) and not name.endswith(".example"):
            sensitive.append((rel, "민감한 파일 이름"))
        elif any(d in parts[:-1] for d in SENSITIVE_DIRS):
            sensitive.append((rel, "보통 커밋하지 않는 폴더"))
        if os.path.isfile(full):
            size = os.path.getsize(full)
            if size >= LARGE_BYTES or (os.path.splitext(name)[1].lower() in LARGE_MODEL_EXT and size > 5 * 1024 * 1024):
                large.append((rel, size))
            for no, label, masked in scan_secrets(full):
                secrets.append((rel, no, label, masked))

    tracked_ignored = [p for p in git(root, "ls-files", "-ci", "--exclude-standard").splitlines() if p]

    print("\n## 하드코딩된 비밀 값 의심")
    for rel, no, label, masked in secrets:
        print(f"- {rel}:{no}  {label}  {masked}")
    if not secrets:
        print("없음")

    print("\n## 민감하거나 커밋하지 않는 파일")
    for rel, why in sensitive:
        print(f"- {rel}  ({why})")
    if not sensitive:
        print("없음")

    print("\n## 큰 파일 (모델 가중치 5MB 초과 또는 50MB 이상)")
    for rel, size in large:
        print(f"- {rel}  {size / 1024 / 1024:.1f}MB")
    if not large:
        print("없음")

    print("\n## .gitignore 대상인데 이미 추적 중 (git rm --cached 필요)")
    for rel in tracked_ignored:
        print(f"- {rel}")
    if not tracked_ignored:
        print("없음")

    print("\n## 나머지 커밋 후보")
    flagged = {r for r, _ in sensitive} | {r for r, _ in large} | {s[0] for s in secrets}
    rest = [f for f in files if f not in flagged]
    for rel in rest:
        print(f"- {rel}")
    if not rest:
        print("없음")


if __name__ == "__main__":
    main()
