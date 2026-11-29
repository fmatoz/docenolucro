# Gera as imagens dos criativos a partir de criativos.html (Chrome headless).
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$chrome = "D:\Program Files\Google\Chrome\Application\chrome.exe"
$ff = "D:\ffmpeg-2026-11-26-git-17de9f8597-full_build\bin\ffmpeg.exe"
$rec1 = "D:\Users\felip\Documents\LowTicket\Doce No Lucro\VSL\ScreenRecording_11-29-2026 02-18-38_1.MP4"
New-Item -ItemType Directory -Force "$here\frames", "$here\png" | Out-Null
# Quadro da tela da receita (sem a barra de status do iPhone) para o criativo "tweet".
& $ff -v error -y -ss 9 -i $rec1 -frames:v 1 -vf "crop=1170:1400:0:140,scale=900:-2" "$here\frames\app-receita.png"
$src = "file:///" + ("$here\criativos.html" -replace '\\', '/')
$items = @{ img1 = "1080,1350"; img2 = "1080,1350"; img3 = "1080,1350"; r1a = "1080,1920"; r1b = "1080,1920"; r1c = "1080,1920"; r1d = "1080,1920"; r1e = "1080,1920"; r1f = "1080,1920"; rend = "1080,1920"; r2 = "1080,1920"; r3a = "1080,1920"; r3b = "1080,1920"; r3c = "1080,1920" }
foreach ($k in $items.Keys) {
  $out = "$here\png\$k.png"
  for ($try = 0; $try -lt 3 -and -not (Test-Path $out); $try++) {
    & $chrome --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files "--window-size=$($items[$k])" "--screenshot=$out" "$src#$k" 2>$null
    Start-Sleep -Milliseconds 700
  }
}
(Get-ChildItem "$here\png").Count
