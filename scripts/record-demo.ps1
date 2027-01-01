param(
    [switch]$Session,
    [string]$SignalDirectory
)

$ErrorActionPreference = "Stop"
$Repository = Split-Path -Parent $PSScriptRoot

if ($Session) {
    $Host.UI.RawUI.WindowTitle = "TreePrinterDemo"
    mode con cols=100 lines=25 | Out-Null
    Set-Location $Repository
    Clear-Host
    Set-Content -LiteralPath (Join-Path $SignalDirectory "ready") -Value "ready"
    while (-not (Test-Path -LiteralPath (Join-Path $SignalDirectory "go"))) {
        Start-Sleep -Milliseconds 100
    }
    Start-Sleep -Milliseconds 700
    Write-Host 'PS> tree-printer documents --max-depth 1 --ignore figures --theme nord' -ForegroundColor Cyan
    & tree-printer documents --max-depth 1 --ignore figures --theme nord
    Start-Sleep -Seconds 4
    Write-Host ''
    Write-Host 'PS> tree-printer documents --stats --ignore figures' -ForegroundColor Cyan
    & tree-printer documents --stats --ignore figures
    Start-Sleep -Seconds 5
    exit
}

$Scratch = Join-Path ([System.IO.Path]::GetTempPath()) ("tree-printer-demo-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Scratch | Out-Null
$RawVideo = Join-Path $Scratch "capture.mp4"
$Palette = Join-Path $Scratch "palette.png"
$Window = Start-Process conhost.exe -ArgumentList @(
    "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
    "-File", "`"$PSCommandPath`"", "-Session", "-SignalDirectory", "`"$Scratch`""
) -WindowStyle Normal -PassThru

try {
    $Deadline = (Get-Date).AddSeconds(20)
    while (-not (Test-Path -LiteralPath (Join-Path $Scratch "ready"))) {
        if ((Get-Date) -gt $Deadline) { throw "Demo console did not become ready." }
        Start-Sleep -Milliseconds 100
    }
    $Capture = Start-Process ffmpeg -WindowStyle Hidden -PassThru -ArgumentList @(
        "-y", "-loglevel", "error", "-f", "gdigrab", "-draw_mouse", "0", "-framerate", "10",
        "-i", "title=TreePrinterDemo", "-t", "11", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "`"$RawVideo`""
    )
    Start-Sleep -Milliseconds 800
    Set-Content -LiteralPath (Join-Path $Scratch "go") -Value "go"
    $Capture.WaitForExit()
    if ($Capture.ExitCode -ne 0) { throw "Terminal capture failed." }
    $Destination = Join-Path $Repository "images/terminal-demo.gif"
    # Trim unused console space and add a quiet margin around the captured text.
    $Frame = "fps=8,crop=760:200:0:0,pad=808:248:24:24:color=0x0b0b0b"
    & ffmpeg -y -loglevel error -i $RawVideo -vf "$Frame,palettegen" $Palette
    if ($LASTEXITCODE -ne 0) { throw "Palette generation failed." }
    & ffmpeg -y -loglevel error -i $RawVideo -i $Palette -lavfi "$Frame[x];[x][1:v]paletteuse" $Destination
    if ($LASTEXITCODE -ne 0) { throw "GIF generation failed." }
    Write-Output "Created $Destination"
}
finally {
    if (-not $Window.HasExited) { Stop-Process -Id $Window.Id -ErrorAction SilentlyContinue }
    foreach ($Name in @("ready", "go", "capture.mp4", "palette.png")) {
        Remove-Item -LiteralPath (Join-Path $Scratch $Name) -Force -ErrorAction SilentlyContinue
    }
    Remove-Item -LiteralPath $Scratch -ErrorAction SilentlyContinue
}
