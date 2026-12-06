# Build K.Noor Downloader: .exe (PyInstaller), portable zip, and installer (Inno Setup).
# Usage:  powershell -ExecutionPolicy Bypass -File build.ps1
# Needs:  Python 3 (py launcher), Inno Setup 6 (optional, for the installer).
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Root    = $PSScriptRoot
$Version = '1.0.0'
$Bin     = Join-Path $Root 'bin'
$Out     = Join-Path $Root 'release'
$Work    = Join-Path $Root 'build'

# 1. Third-party tools (downloaded, not stored in git)
New-Item -ItemType Directory -Force $Bin | Out-Null
if (-not (Test-Path "$Bin\yt-dlp.exe")) {
    Write-Host 'Downloading yt-dlp...'
    Invoke-WebRequest https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe -OutFile "$Bin\yt-dlp.exe"
}
if (-not (Test-Path "$Bin\ffmpeg.exe")) {
    Write-Host 'Downloading ffmpeg (LGPL build)...'
    $z = "$env:TEMP\ffmpeg-lgpl.zip"; $x = "$env:TEMP\ffmpeg-lgpl"
    Invoke-WebRequest https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n9.1-latest-win64-lgpl-9.1.zip -OutFile $z
    Expand-Archive $z -DestinationPath $x -Force
    Get-ChildItem $x -Recurse -Include ffmpeg.exe, ffprobe.exe | Copy-Item -Destination $Bin -Force
    Remove-Item -Recurse -Force $z, $x
}
if (-not (Test-Path "$Bin\deno.exe")) {
    Write-Host 'Downloading deno...'
    $z = "$env:TEMP\deno.zip"
    Invoke-WebRequest https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip -OutFile $z
    Expand-Archive $z -DestinationPath $Bin -Force
    Remove-Item $z
}

# 2. Icon + exe
py "$Root\tools\make_icon.py"
py -m PyInstaller --noconfirm --clean --windowed --name KNoorDownloader `
    --icon "$Root\assets\icon.ico" --distpath "$Work\dist" --workpath "$Work\work" --specpath $Work `
    "$Root\Downloader.pyw"
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }

# 3. Assemble app folder: exe + _internal + bin + assets + licenses
$App = "$Work\dist\KNoorDownloader"
Copy-Item $Bin "$App\bin" -Recurse -Force
New-Item -ItemType Directory -Force "$App\assets" | Out-Null
Copy-Item "$Root\assets\icon.ico" "$App\assets\" -Force
Copy-Item "$Root\licenses" "$App\licenses" -Recurse -Force
Copy-Item "$Root\LICENSE", "$Root\THIRD_PARTY_NOTICES.md" $App -Force

# 4. Portable zip
New-Item -ItemType Directory -Force $Out | Out-Null
$Zip = "$Out\KNoorDownloader-$Version-portable.zip"
if (Test-Path $Zip) { Remove-Item $Zip }
Compress-Archive -Path "$App\*" -DestinationPath $Zip -CompressionLevel Optimal
Write-Host "Portable: $Zip"

# 5. Installer (Inno Setup)
$Iscc = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
          "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
          "$env:ProgramFiles\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($Iscc) {
    & $Iscc "/DAppVersion=$Version" "/DSourceDir=$App" "/DOutDir=$Out" "$Root\installer\KNoorDownloader.iss"
    if ($LASTEXITCODE -ne 0) { throw 'Inno Setup failed' }
} else {
    Write-Warning 'Inno Setup 6 not found: skipped the installer (winget install JRSoftware.InnoSetup).'
}

# 6. Checksums for the GitHub release page
Get-ChildItem $Out -File -Include *.zip, *.exe -Recurse | ForEach-Object {
    "{0}  {1}" -f (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower(), $_.Name
} | Set-Content "$Out\SHA256SUMS.txt" -Encoding ascii
Get-ChildItem $Out | Select-Object Name, @{n = 'MB'; e = { [math]::Round($_.Length / 1MB, 1) } }
