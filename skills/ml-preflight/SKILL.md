---
name: ml-preflight
description: ML 학습·평가를 돌리기 전에 파이썬 환경(torch, ultralytics, polars 등 버전 호환, CPU/GPU, import 오류)을 점검하고, 라이브러리 동작 질문은 설치된 소스를 직접 열어 확인한다. YOLO·SAHI·PyTorch 학습을 시작하려 할 때, 학습이 import 오류로 실패했을 때, "학습 전에 환경 확인", "best.pt 언제 저장돼?"처럼 라이브러리 내부 동작을 물을 때 사용한다.
---

# ML 학습 전 점검

학습을 시작하기 전에 환경 문제를 먼저 찾아낸다. 이 스킬은 점검과 보고까지만 한다. 학습은 사용자가 승인한 뒤에 시작한다.

## 1. 점검할 파이썬 정하기

- 어느 환경에서 학습할지 모르면 먼저 묻는다. conda를 쓰면 `conda env list`, venv를 쓰면 프로젝트의 `.venv` 폴더를 확인한다.
- 그 환경의 파이썬 실행 파일을 직접 실행한다. Windows에서는 `conda run`이 cp949 인코딩 오류를 낼 수 있으므로 쓰지 않는다.
  - conda (Windows): `<conda 설치 경로>\envs\<환경 이름>\python.exe`
  - conda (macOS/Linux): `<conda 설치 경로>/envs/<환경 이름>/bin/python`
  - venv: `.venv\Scripts\python.exe` 또는 `.venv/bin/python`

## 2. 점검 스크립트 실행

스크립트는 이 SKILL.md가 있는 폴더의 `scripts/check_env.py`다.

```
<환경의 python> <이 스킬 폴더>/scripts/check_env.py [추가 패키지 ...]
```

출력에는 파이썬 버전, 패키지별 버전·import 결과·설치 위치, CUDA 사용 여부, `pip check` 결과가 나온다. 프로젝트에 `requirements.txt`가 있으면 거기 적힌 패키지도 추가 인자로 넘긴다. 패키지마다 별도 프로세스에서 import하므로, 한 패키지가 프로세스를 죽여도 점검은 끝까지 진행된다.

## 3. 결과 판단

- **import 실패**: 오류 메시지를 근거로 원인(버전 불일치, 누락된 의존성)을 짚는다.
- **import 중 프로세스 비정상 종료**: Windows 코드 `3221225501`(0xC000001D)이나 Linux의 SIGILL은 CPU가 그 패키지 빌드의 명령어(avx2 등)를 지원하지 않는다는 뜻이다. 오래된 CPU에서 polars가 대표적이다. 경고 메시지가 권하는 대안(예: `polars[rtcompat]`)을 알려 주고, 학습 코드가 그 패키지를 실제로 import하는지 소스에서 확인한다.
- **pip check 충돌**: 학습 코드가 실제로 쓰는 패키지와 관련 있는지 구분해서 알려 준다.
- **버전 호환성**: 어느 버전 조합이 맞는지 기억으로 단정하지 않는다. 설치된 메타데이터(`pip show <패키지>`의 Requires)나 소스의 import 부분을 확인해서 판단한다. 확인하지 못했으면 "확인 못 함"이라고 쓴다.
- **CPU 전용**(CUDA 사용 가능: False): 학습 설정에 `device="cpu"`를 명시하고, batch·imgsz·workers를 작게 잡으라고 권한다. 예상 소요 시간이 길다는 점도 알린다.

## 4. 라이브러리 동작 질문은 소스로 확인

"best.pt는 언제 저장돼?", "early stopping 기준은?" 같은 질문은 기억으로 답하지 않는다.

1. 스크립트 출력의 설치 위치에서 소스 폴더를 찾는다.
2. 관련 키워드(`best.pt`, `patience`, `save_model` 등)로 검색해서 해당 코드를 연다.
3. 답변에 근거가 된 파일 경로와 줄 번호를 함께 적는다.

## 5. 보고

사용자의 언어로 아래 형식에 맞춰 짧게 보고한다.

```
## 환경 점검 결과: <환경 이름>
| 항목 | 결과 | 비고 |
|---|---|---|
| Python | 3.11.x | |
| torch | 2.x.x | CPU 전용 |
| ultralytics | 8.x.x | import OK |
| ... | | |

**문제:** (없으면 "없음")
**권장 조치:** 실행할 명령을 그대로 적는다
**학습 시작 가능 여부:** 가능 / 조치 후 가능
```

문제를 고치는 명령(pip install 등)은 실행하기 전에 사용자에게 확인받는다.
