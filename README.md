# ml-preflight

ML 학습을 돌리기 전에 파이썬 환경을 점검하는 Claude Code 스킬입니다.

학습을 몇 분 돌린 뒤에야 import 오류, 버전 충돌, CPU 미지원 패키지 때문에 멈추는 일을 줄이려고 만들었습니다.

## 하는 일

- torch, torchvision, ultralytics, numpy, polars, pandas, opencv, sahi, pillow의 버전과 import 가능 여부, 설치 위치 확인
- 패키지마다 별도 프로세스에서 import하므로, 한 패키지가 프로세스를 죽여도(예: avx2가 없는 CPU에서 polars) 점검은 끝까지 진행
- CUDA 사용 가능 여부와 torch 스레드 수 확인, CPU 전용이면 학습 설정 권장
- `pip check`로 의존성 충돌 확인
- "best.pt는 언제 저장돼?" 같은 라이브러리 동작 질문은 설치된 소스를 직접 열어 파일 경로와 줄 번호로 답변
- 결과를 표로 보고하고, 고치는 명령은 실행 전에 확인

## 설치

Claude Code에서 아래 두 명령을 입력합니다.

```
/plugin marketplace add wlsdn020416/ml-preflight
/plugin install ml-preflight@ml-preflight
```

설치 후 Claude Code를 다시 시작합니다.

## 사용

자연어로 요청하면 스킬이 자동으로 호출됩니다.

```
sahi 환경에서 YOLO 학습 돌리기 전에 환경 확인해 줘
ultralytics에서 best.pt 언제 저장돼?
```

직접 호출할 수도 있습니다.

```
/ml-preflight:ml-preflight
```

스크립트만 따로 실행할 수도 있습니다. 점검할 환경의 파이썬으로 실행하고, 확인할 패키지를 더 넘길 수 있습니다.

```powershell
& "<conda 경로>\envs\<환경>\python.exe" skills\ml-preflight\scripts\check_env.py timm albumentations
```

## 출력 예시

```
## 패키지 (버전 / import / 설치 위치)
- torch 2.15.0: import OK  (...\site-packages\torch)
- ultralytics 8.4.239: import OK  (...\site-packages\ultralytics)
- polars 2.2.0: import 중 프로세스 비정상 종료(코드 3221225501)  -> ...RuntimeWarning: Missing required CPU features.
- pandas: 설치 안 됨

## 디바이스
CUDA 사용 가능 : False
torch 스레드   : 4

## 의존성 충돌 (pip check)
No broken requirements found.
```

## 제거

```
/plugin uninstall ml-preflight@ml-preflight
/plugin marketplace remove ml-preflight
```

## 구조

```
.claude-plugin/
  marketplace.json   이 레포를 마켓플레이스로 등록
  plugin.json        플러그인 정보
skills/ml-preflight/
  SKILL.md           점검·판단·보고 절차
  scripts/check_env.py
```

## 라이선스

MIT
