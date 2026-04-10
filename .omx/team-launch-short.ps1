$tmuxDir = 'C:\Users\phuct\AppData\Local\Microsoft\WinGet\Packages\marlocarlo.psmux_Microsoft.Winget.Source_8wekyb3d8bbwe'
$codexDir = 'C:\Users\phuct\AppData\Roaming\npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\codex'
$env:PATH = "$tmuxDir;$codexDir;$env:PATH"
$env:OMX_TEAM_WORKER_LAUNCH_MODE = 'prompt'
Set-Location 'C:\HCMUS\OMX\career-dna-vietnam-platform'
Write-Output ("TMUX=" + $env:TMUX)
omx team 3:executor "docs overhaul"
Write-Output ("EXIT=" + $LASTEXITCODE)
Start-Sleep -Seconds 60
