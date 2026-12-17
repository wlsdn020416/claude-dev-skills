# claude-dev-skills

Claude Code로 개발하면서 반복해서 불편했던 점을 해결하려고 만든 스킬 모음입니다. 필요한 스킬만 골라서 설치할 수 있습니다.

## 만든 배경: 내 사용 리포트

이 스킬들은 제 Claude Code 사용 인사이트 리포트를 바탕으로 만들었습니다. 리포트는 2026-12-07 ~ 2026-12-17 동안의 18개 세션, 메시지 189건을 분석해 자주 한 작업과 자주 막힌 지점을 정리한 것입니다. 각 스킬이 리포트의 어떤 내용에서 나왔는지는 아래 표의 "리포트 근거"에 적었습니다.

| 스킬 | 하는 일 | 리포트 근거 |
|---|---|---|
| [ml-preflight](plugins/ml-preflight/skills/ml-preflight/SKILL.md) | ML 학습 전에 torch·ultralytics·polars 버전, import, CUDA, 의존성 충돌을 점검하고, 라이브러리 동작 질문은 설치된 소스로 확인 | CPU 전용 PC에서 Polars 비호환으로 턴을 소모했고, `best.pt` 저장 시점 설명이 틀렸음 |
| [safe-commit](plugins/safe-commit/skills/safe-commit/SKILL.md) | 커밋 전에 비밀 값, `.env`, 모델 가중치, 이미 추적 중인 무시 대상 파일을 점검한 뒤 커밋·푸시 | 가장 많았던 요청이 commit/push(21회)였고, 개인 파일 제외와 untrack이 매번 반복됨 |
| [study-writeup](plugins/study-writeup/skills/study-writeup/SKILL.md) | 실습 폴더 코드를 실제로 실행하고 그 결과로 README와 짧은 블로그 글 작성 | 거의 모든 학습 모듈을 README·Velog로 마무리했지만, 글이 길거나 원치 않는 코드 설명이 섞여 다시 씀 |
| [secrets-to-env](plugins/secrets-to-env/skills/secrets-to-env/SKILL.md) | 하드코딩된 API 키를 찾아 `.env`·환경변수로 옮기고 `.env.example`, `.gitignore`, 히스토리 노출 여부 정리 | 챗봇 프로젝트들에서 API 키를 환경변수로 옮기는 작업이 반복됨 |
| [win-dev-doctor](plugins/win-dev-doctor/skills/win-dev-doctor/SKILL.md) | Windows에서 git·gh·python 미설치, PATH, gh 로그인, cp949 인코딩, 실행 정책, 긴 경로 문제 진단 | Git·gh 미설치, PATH, `conda run` cp949 같은 Windows 환경 문제로 턴을 소모함 |

## 설치

Claude Code에서 마켓플레이스를 한 번 추가합니다.

```
/plugin marketplace add wlsdn020416/claude-dev-skills
```

그다음 `/plugin`을 입력해 목록에서 원하는 스킬을 골라 설치하거나, 이름으로 바로 설치합니다.

```
/plugin install safe-commit@claude-dev-skills
/plugin install ml-preflight@claude-dev-skills
/plugin install study-writeup@claude-dev-skills
/plugin install secrets-to-env@claude-dev-skills
/plugin install win-dev-doctor@claude-dev-skills
```

설치 후 Claude Code를 다시 시작합니다.

## 사용

자연어로 요청하면 해당 스킬이 자동으로 호출됩니다.

| 스킬 | 이렇게 말하면 호출됨 | 직접 호출 |
|---|---|---|
| ml-preflight | "학습 돌리기 전에 환경 확인해 줘", "best.pt 언제 저장돼?" | `/ml-preflight:ml-preflight` |
| safe-commit | "커밋하고 푸시해 줘", "chatbot/ 빼고 커밋" | `/safe-commit:safe-commit` |
| study-writeup | "이 폴더 README 써 줘", "벨로그 글로 정리해 줘" | `/study-writeup:study-writeup` |
| secrets-to-env | "API 키 환경변수로 옮겨 줘" | `/secrets-to-env:secrets-to-env` |
| win-dev-doctor | "gh 명령어를 찾을 수 없대", "cp949 에러 나" | `/win-dev-doctor:win-dev-doctor` |

스킬끼리 이어서 쓰도록 만들었습니다. 예를 들어 `safe-commit`이 비밀 값을 찾으면 `secrets-to-env`로, `study-writeup`이 글을 다 쓰면 `safe-commit`으로 넘깁니다. 연결된 스킬이 설치돼 있지 않아도 각 스킬은 혼자 동작합니다.

## 점검 스크립트

`study-writeup`을 뺀 네 스킬에는 점검 스크립트가 들어 있습니다. 스크립트는 상태를 읽기만 하고 아무것도 바꾸지 않습니다. 비밀 값은 앞 4글자만 출력합니다.

| 스크립트 | 실행 |
|---|---|
| `ml-preflight/.../check_env.py` | `<점검할 환경의 python> check_env.py [추가 패키지 ...]` |
| `safe-commit/.../check_commit.py` | `python check_commit.py [저장소 경로]` |
| `secrets-to-env/.../find_secrets.py` | `python find_secrets.py [폴더]` |
| `win-dev-doctor/.../check_win.ps1` | `powershell -NoProfile -ExecutionPolicy Bypass -File check_win.ps1` |

## 스킬 밖에서 해결할 것

리포트에서 나온 불편 중 일부는 스킬보다 각자의 `CLAUDE.md`에 규칙으로 두는 편이 맞습니다.

```markdown
- 항상 한국어로 답변한다. 첫 답변, 오류 설명, README, 블로그 글도 포함한다.
- '06'처럼 짧게 말하면 현재 저장소에서 그 번호로 시작하는 폴더(예: 06_openapi/)를 뜻한다.
- 여러 질문에 'abb네아니요'처럼 몰아서 답하면 글자·단어를 질문 순서대로 대응시킨다.
```

## 제거

```
/plugin uninstall <스킬 이름>@claude-dev-skills
/plugin marketplace remove claude-dev-skills
```

## 구조

```
.claude-plugin/marketplace.json     스킬 목록 (마켓플레이스)
plugins/<스킬 이름>/
  .claude-plugin/plugin.json        플러그인 정보
  skills/<스킬 이름>/SKILL.md        절차
  skills/<스킬 이름>/scripts/        점검 스크립트
```

## 라이선스

MIT
