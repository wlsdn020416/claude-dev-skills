"""ML 학습 전 환경 점검: 파이썬, 주요 패키지 버전, import 가능 여부, 디바이스, 의존성 충돌을 출력한다.

사용법: <점검할 환경의 python.exe> check_env.py [추가 패키지 ...]
"""
import importlib.metadata as md
import os
import platform
import subprocess
import sys

DEFAULT_PACKAGES = [
    "torch", "torchvision", "ultralytics", "numpy", "polars",
    "pandas", "opencv-python", "sahi", "pillow",
]
# 배포 이름과 import 이름이 다른 패키지
IMPORT_NAMES = {"opencv-python": "cv2", "pillow": "PIL"}


def section(title):
    print(f"\n## {title}", flush=True)


def try_import(module_name):
    """별도 프로세스에서 import한다. 패키지가 프로세스를 죽여도(예: CPU 미지원) 점검은 계속된다."""
    code = (
        "import os\n"
        f"import {module_name} as m\n"
        "print(os.path.dirname(getattr(m, '__file__', '') or ''))"
    )
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           env=env, timeout=120)
    except subprocess.TimeoutExpired:
        return "import 시간 초과", "(120초)"
    lines = [l.strip() for l in r.stderr.splitlines() if l.strip()]
    warning = next((l for l in lines if "Warning:" in l), "")
    if r.returncode == 0:
        note = f" [경고: {warning}]" if warning else ""
        return "import OK", f"({r.stdout.strip()}){note}"
    if r.returncode != 1:  # 파이썬 예외가 아니라 프로세스가 죽은 경우
        reason = warning or (lines[-1] if lines else "출력 없음")
        return f"import 중 프로세스 비정상 종료(코드 {r.returncode})", f"-> {reason}"
    return "import 실패", f"-> {lines[-1] if lines else '출력 없음'}"


def main():
    # Windows에서 파이프로 실행하면 기본 cp949로 출력돼 한글이 깨진다
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    packages = DEFAULT_PACKAGES + sys.argv[1:]

    section("파이썬")
    print(f"실행 파일 : {sys.executable}")
    print(f"버전      : {platform.python_version()}")
    print(f"OS        : {platform.platform()}")
    print(f"CPU 코어  : {os.cpu_count()}")

    section("패키지 (버전 / import / 설치 위치)")
    for name in packages:
        try:
            version = md.version(name)
        except md.PackageNotFoundError:
            print(f"- {name}: 설치 안 됨")
            continue
        module_name = IMPORT_NAMES.get(name, name.replace("-", "_"))
        status, detail = try_import(module_name)
        print(f"- {name} {version}: {status}  {detail}")

    section("디바이스")
    try:
        import torch
        print(f"CUDA 사용 가능 : {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"GPU            : {torch.cuda.get_device_name(0)}")
        print(f"torch 스레드   : {torch.get_num_threads()}")
    except Exception as e:
        print(f"torch 확인 불가: {type(e).__name__}: {e}")

    section("의존성 충돌 (pip check)")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    print((result.stdout + result.stderr).strip() or "출력 없음")


if __name__ == "__main__":
    main()
