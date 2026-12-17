# Windows 개발 환경 진단: 도구 설치·PATH·인증·인코딩·실행 정책을 점검한다. 아무것도 바꾸지 않는다.
# 사용법: powershell -NoProfile -ExecutionPolicy Bypass -File check_win.ps1 [추가 명령 ...]

param([string[]]$Extra = @())

function Write-Section($title) { Write-Output ""; Write-Output "## $title" }

function Get-ToolInfo($name, $versionArgs) {
    $cmds = @(Get-Command $name -All -ErrorAction SilentlyContinue | Where-Object { $_.CommandType -eq 'Application' })
    if ($cmds.Count -eq 0) { return "- ${name}: 없음 (PATH에서 찾지 못함)" }
    $first = $cmds[0].Source
    $note = ""
    if ($name -like "python*" -and $first -like "*\WindowsApps\*") { $note = "  [주의: Microsoft Store 바로가기(실제 설치 아님)일 수 있음]" }
    $ver = ""
    try { $ver = (& $first @versionArgs 2>&1 | Select-Object -First 1) -join "" } catch { $ver = "버전 확인 실패" }
    $line = "- ${name}: $ver  ($first)$note"
    # 같은 폴더의 npm.cmd와 npm처럼 한 설치에 딸린 파일은 하나로 본다
    $dirs = @($cmds | ForEach-Object { Split-Path $_.Source -Parent } | Select-Object -Unique)
    if ($dirs.Count -gt 1) { $line += "`n    다른 폴더에 같은 이름이 $($dirs.Count)곳 (첫 번째가 실행됨): " + ($dirs -join " | ") }
    return $line
}

Write-Section "시스템"
Write-Output "OS        : $([Environment]::OSVersion.VersionString)"
Write-Output "PowerShell: $($PSVersionTable.PSVersion)"
Write-Output "사용자 폴더 경로에 한글/공백: $(if ($env:USERPROFILE -match '[^\x00-\x7F]| ') { '있음 (일부 도구가 실패할 수 있음)' } else { '없음' })"

Write-Section "개발 도구"
$tools = [ordered]@{
    "git" = @("--version"); "gh" = @("--version"); "python" = @("--version"); "py" = @("--version");
    "conda" = @("--version"); "pip" = @("--version"); "node" = @("--version"); "npm" = @("--version");
    "code" = @("--version"); "claude" = @("--version"); "winget" = @("--version")
}
foreach ($e in $Extra) { if (-not $tools.Contains($e)) { $tools[$e] = @("--version") } }
foreach ($t in $tools.Keys) { Get-ToolInfo $t $tools[$t] }

Write-Section "Git 설정"
if (Get-Command git -ErrorAction SilentlyContinue) {
    $uname = git config --global user.name
    $umail = git config --global user.email
    Write-Output "user.name   : $(if ($uname) { '설정됨' } else { '없음 -> 커밋 시 오류' })"
    Write-Output "user.email  : $(if ($umail) { '설정됨' } else { '없음 -> 커밋 시 오류' })"
    Write-Output "core.autocrlf: $(git config --global core.autocrlf)"
    Write-Output "core.longpaths: $(git config --global core.longpaths)"
} else { Write-Output "git 없음" }

Write-Section "GitHub 인증 (gh)"
if (Get-Command gh -ErrorAction SilentlyContinue) {
    $null = gh auth status 2>&1
    if ($LASTEXITCODE -eq 0) { Write-Output "로그인됨" } else { Write-Output "로그인 안 됨 -> 사용자가 직접 'gh auth login' 실행 필요" }
} else { Write-Output "gh 없음" }

Write-Section "PATH"
$machine = [Environment]::GetEnvironmentVariable("Path", "Machine") -split ";" | Where-Object { $_ }
$user = [Environment]::GetEnvironmentVariable("Path", "User") -split ";" | Where-Object { $_ }
$current = $env:Path -split ";" | Where-Object { $_ }
Write-Output "항목 수: 시스템 $($machine.Count), 사용자 $($user.Count), 현재 세션 $($current.Count)"
$userLen = ([Environment]::GetEnvironmentVariable("Path", "User")).Length
Write-Output "사용자 PATH 길이: $userLen 자$(if ($userLen -gt 1024) { '  [주의: setx는 1024자에서 잘림. setx로 PATH를 고치지 말 것]' })"
$missing = $current | Where-Object { -not (Test-Path ([Environment]::ExpandEnvironmentVariables($_))) }
foreach ($m in $missing) { Write-Output "- 존재하지 않는 경로: $m" }
$dups = $current | Group-Object { $_.TrimEnd('\').ToLower() } | Where-Object { $_.Count -gt 1 }
foreach ($d in $dups) { Write-Output "- 중복: $($d.Name) ($($d.Count)번)" }
$saved = @($machine + $user | ForEach-Object { [Environment]::ExpandEnvironmentVariables($_).TrimEnd('\').ToLower() })
$notInSession = $saved | Where-Object { ($current | ForEach-Object { $_.TrimEnd('\').ToLower() }) -notcontains $_ } | Select-Object -Unique
if ($notInSession) {
    Write-Output "저장된 PATH에는 있는데 현재 세션에는 없는 항목 (설치 후 터미널을 다시 열지 않은 경우):"
    foreach ($n in $notInSession) { Write-Output "- $n" }
}

Write-Section "인코딩"
$acp = (Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\Nls\CodePage" -ErrorAction SilentlyContinue).ACP
Write-Output "시스템 ANSI 코드 페이지: $acp$(if ($acp -eq '949') { '  (cp949: 파이썬 open()·subprocess 기본 인코딩이 cp949가 됨)' })"
Write-Output "콘솔 출력 인코딩: $([Console]::OutputEncoding.WebName)"
Write-Output "PYTHONUTF8: $(if ($env:PYTHONUTF8) { $env:PYTHONUTF8 } else { '설정 안 됨' })"
Write-Output "PYTHONIOENCODING: $(if ($env:PYTHONIOENCODING) { $env:PYTHONIOENCODING } else { '설정 안 됨' })"

Write-Section "PowerShell 실행 정책"
Write-Output "현재 적용: $(Get-ExecutionPolicy)"
Write-Output "CurrentUser: $(Get-ExecutionPolicy -Scope CurrentUser)"

Write-Section "긴 경로(260자 제한)"
$lp = (Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -ErrorAction SilentlyContinue).LongPathsEnabled
Write-Output "LongPathsEnabled: $(if ($lp -eq 1) { '켜짐' } else { '꺼짐 (깊은 node_modules·pip 설치에서 오류 가능)' })"
