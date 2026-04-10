$tmuxDir = 'C:\Users\phuct\AppData\Local\Microsoft\WinGet\Packages\marlocarlo.psmux_Microsoft.Winget.Source_8wekyb3d8bbwe'
$codexDir = 'C:\Users\phuct\AppData\Roaming\npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\codex'
$env:PATH = "$tmuxDir;$codexDir;$env:PATH"
$env:OMX_TEAM_WORKER_LAUNCH_MODE = 'prompt'
Set-Location 'C:\HCMUS\OMX\career-dna-vietnam-platform'
Write-Output ("TMUX=" + $env:TMUX)
omx team 3:executor "Từ giờ dựa vào những gì đã observe được hãy cập nhật doc của project của tôi cho đầy đủ nhất, có thể tạo thêm folder, file để specify rõ các mục quan trọng, triển khai, scope,... rõ ràng, nếu muốn gộp file hay gì đó thì cứ làm, miễn sao cuối cùng có 1 doc hoàn chỉnh, có thể vẽ được visualization, flow, ... bên cạnh tech thì còn có business insight nữa nhé, và đối với các options thì có thể đưa vào tradeoff nếu có"
Write-Output ("EXIT=" + $LASTEXITCODE)
Start-Sleep -Seconds 60
