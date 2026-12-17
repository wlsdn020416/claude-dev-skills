---
name: win-dev-doctor
description: Windows 개발 환경 문제를 진단한다. git·gh·python·conda·node를 찾을 수 없음, 설치했는데 명령이 안 됨(PATH), gh 로그인, 한글 깨짐·UnicodeDecodeError cp949, conda run 인코딩 오류, Activate.ps1 실행 정책 오류, 긴 경로 오류가 날 때 사용한다. "git이 안 돼", "gh 명령어를 찾을 수 없대", "한글이 깨져", "cp949 에러" 같은 말에 쓴다.
---

# Windows 개발 환경 진단

먼저 진단만 하고, 고치는 명령은 사용자에게 확인받은 뒤 실행한다. Windows가 아니면 이 스킬을 쓰지 않는다.

## 1. 진단 스크립트 실행

스크립트는 이 SKILL.md가 있는 폴더의 `scripts/check_win.ps1`이다. 아무것도 바꾸지 않는다.

```
powershell -NoProfile -ExecutionPolicy Bypass -File <이 스킬 폴더>/scripts/check_win.ps1 [추가로 확인할 명령 ...]
```

출력: 개발 도구 설치·버전·위치, Git 사용자 설정, gh 로그인, PATH(없는 경로, 중복, 세션 미반영), 인코딩, 실행 정책, 긴 경로 설정.

## 2. 증상별 해결

### 명령을 찾을 수 없음
- **설치 안 됨**: `winget install --id Git.Git -e`, `winget install --id GitHub.cli -e`, `winget install --id Python.Python.3.12 -e` 처럼 설치한다.
- **설치했는데 안 됨**: 출력의 "저장된 PATH에는 있는데 현재 세션에는 없는 항목"에 해당하면 터미널(또는 VS Code, Claude Code)을 완전히 닫았다 다시 열면 된다. 이게 가장 흔한 원인이다.
- **python이 Microsoft Store를 엶**: `WindowsApps` 경로의 python이 먼저 잡힌 것이다. 설정 > 앱 > 고급 앱 설정 > 앱 실행 별칭에서 python 별칭을 끄거나, 실제 설치 경로가 PATH에서 앞서게 한다.
- **같은 이름이 여러 개**: 첫 번째 경로가 실행된다. 의도한 것이 아니면 PATH 순서를 바꾼다.

### PATH 고치기
- `setx PATH ...`는 1024자에서 잘려 PATH를 망가뜨릴 수 있으므로 쓰지 않는다.
- 사용자 PATH에 추가할 때는 다음처럼 한다 (실행 전 확인받기):
  ```powershell
  $p = [Environment]::GetEnvironmentVariable("Path", "User")
  [Environment]::SetEnvironmentVariable("Path", "$p;<추가할 경로>", "User")
  ```
- 시스템 PATH는 관리자 권한이 필요하므로 사용자에게 안내만 한다.

### gh 로그인
`gh auth login`은 브라우저 인증이 필요한 대화형 명령이라 사용자가 직접 실행해야 한다. Claude Code에서는 프롬프트에 `! gh auth login`을 입력하라고 안내한다.

### Git 사용자 설정 없음
```powershell
git config --global user.name "<이름>"
git config --global user.email "<이메일>"
```
이름과 이메일은 사용자에게 물어서 넣는다. 추측하지 않는다.

### 한글 깨짐, cp949 오류
- `UnicodeDecodeError: 'cp949'`: 파이썬이 파일을 cp949로 읽은 것이다. 코드에서 `open(..., encoding="utf-8")`을 명시하거나, 사용자 환경변수 `PYTHONUTF8=1`을 설정한다.
- `conda run`에서 인코딩 오류: `conda run` 대신 그 환경의 `python.exe`를 직접 실행한다(`<conda 경로>\envs\<환경>\python.exe`).
- 출력 한글이 깨짐: 실행 전 `$env:PYTHONIOENCODING="utf-8"`을 설정한다.
- PowerShell 5.1 스크립트(.ps1)의 한글이 깨지거나 구문 오류: 파일을 UTF-8 **BOM 포함**으로 저장한다.

### 실행 정책 (Activate.ps1을 실행할 수 없음)
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
현재 사용자에게만 적용된다. 되돌리기: `Set-ExecutionPolicy -Scope CurrentUser Undefined`.

### 긴 경로 오류
관리자 PowerShell에서 레지스트리 `LongPathsEnabled`를 1로 바꾸고 `git config --global core.longpaths true`를 설정해야 한다. 관리자 권한이 필요하므로 명령만 안내한다.

## 3. 보고

사용자의 언어로 보고한다: 발견한 문제, 원인, 실행할 명령(또는 이미 실행한 명령과 결과), 터미널 재시작이 필요한지. 고친 뒤에는 스크립트를 다시 돌려 해결됐는지 확인한다.
