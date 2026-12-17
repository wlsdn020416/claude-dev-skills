"""코드에 하드코딩된 API 키·토큰·비밀번호를 찾는다.

사용법: python find_secrets.py [폴더]   (기본: 현재 폴더)
값은 앞 4글자만 보여 주고 나머지는 가린다. 결과가 있으면 종료 코드 1.
"""
import os
import re
import sys

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "site-packages",
             "dist", "build", ".ipynb_checkpoints", ".mypy_cache", ".pytest_cache"}
SKIP_FILES = {".env"}  # .env는 원래 비밀 값을 두는 곳
TEXT_EXT = {".py", ".ipynb", ".js", ".ts", ".jsx", ".tsx", ".json", ".yaml", ".yml", ".toml",
            ".ini", ".cfg", ".txt", ".md", ".html", ".sh", ".ps1", ".bat", ".example", ""}  # .example: .env.example에 진짜 키가 들어간 경우

SECRET_PATTERNS = [
    ("OpenAI/Anthropic 키", r"sk-(?:ant-)?[A-Za-z0-9_\-]{20,}"),
    ("Groq 키", r"gsk_[A-Za-z0-9]{20,}"),
    ("Hugging Face 토큰", r"hf_[A-Za-z0-9]{30,}"),
    ("GitHub 토큰", r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})"),
    ("AWS 액세스 키", r"AKIA[0-9A-Z]{16}"),
    ("Google API 키", r"AIza[0-9A-Za-z_\-]{35}"),
    ("Slack 토큰", r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    ("키·비밀번호 대입", r"(?i)(?:api[_-]?key|secret|token|password|passwd)\w*\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"),
]


def mask(value):
    return value[:4] + "*" * 6


def main():
    # Windows에서 파이프로 실행하면 기본 cp949로 출력돼 한글이 깨진다
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    found = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name in SKIP_FILES or (name.startswith(".env.") and not name.endswith(".example")):
                continue
            ext = os.path.splitext(name)[1].lower()
            if ext not in TEXT_EXT:
                continue
            path = os.path.join(dirpath, name)
            try:
                if os.path.getsize(path) > 2 * 1024 * 1024:
                    continue
                with open(path, encoding="utf-8", errors="ignore") as f:
                    for no, line in enumerate(f, 1):
                        for label, pat in SECRET_PATTERNS:
                            m = re.search(pat, line)
                            if m:
                                found += 1
                                print(f"{os.path.relpath(path, root)}:{no}  {label}  {mask(m.group(0))}")
                                break
            except OSError:
                continue
    print(f"\n의심 항목: {found}개")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
