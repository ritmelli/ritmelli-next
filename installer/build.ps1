# Freezes ritmelli.exe into dist\ritmelli with ritmelli.spec, by the PyInstaller of the
# build group, with our bootloaders in place of the ones it ships: the ready-made ones
# are the start of many malware files, and antivirus marks the app with them. First it
# builds the filter with the same version and writes its sources digest next to it. Then
# it downloads deno.exe and the ffmpeg.exe that v0.7.0 ships, built for audio alone, into
# installer\vendor, each checked against its sha256 below: the spec puts both in
# _internal\bin. After the freeze, third_party.py writes the third-party notices into
# dist\TERCEIROS.txt. Last, it compiles ritmelli.iss into dist\Ritmelli-<version>-setup.exe.
# Usage: build.ps1 -Version <x.y.z> [-Channel test]
#   -Channel test makes a test build, 0.900.N, whose setup refuses a PC without the hook
param(
  [Parameter(Mandatory)][ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version,
  [ValidateSet('test')][string]$Channel
)
$ErrorActionPreference = 'Stop'
# build_info.py names the channel by the version: the setup must do what it says
if ($Channel -eq 'test' -and $Version -notmatch '^0\.900\.\d+$') { throw "a test build is 0.900.N, not $Version" }
if ($Channel -ne 'test' -and $Version -match '^0\.900\.\d+$') { throw "$Version is the number of a test build: add -Channel test" }
# to change one: its URL and the sha256 of the file that URL gives
$Pinned = @{ Url = 'https://github.com/denoland/deno/releases/download/v2.9.8/deno-x86_64-pc-windows-msvc.zip'
             Sha = 'cba84b26e0df5ae7f74fc66b86a95b866872a86292ebd84fa1e959927edd93bf' },
          @{ Url = 'https://raw.githubusercontent.com/ritmelli/ritmelli/v0.7.0/instalador/ffmpeg/bin/ffmpeg.exe'
             Sha = 'ff8374f4d9830ac757ad478fb268c2cb051578ef2d69ffca005667ef1b5c728a' }
# without the progress bar, Invoke-WebRequest of PowerShell 5 downloads many times faster
$ProgressPreference = 'SilentlyContinue'

# PowerShell 5 makes each stderr line of a program an error: only the exit code counts
function Run($name, [scriptblock]$cmd) {
  $before = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  try { & $cmd 2>&1 | ForEach-Object { "$_" } } finally { $ErrorActionPreference = $before }
  if ($LASTEXITCODE -ne 0) { throw "$name exited with $LASTEXITCODE" }
}

# a short path: inside a long one, a package path goes past the 260 characters of Windows
$env:UV_PROJECT_ENVIRONMENT = Join-Path $env:LOCALAPPDATA 'ritmelli-next-build'
$env:RITMELLI_VERSION = $Version
Push-Location (Split-Path $PSScriptRoot)
try {
  Run 'uv sync' { uv sync --locked --group build }
  Run 'compila.bat' { cmd /c filter\apo\compila.bat $Version }
  Run 'sources digest' { uv run --no-sync python installer\build_info.py sources filter\apo\saida\micfx.sources }
  $ours = Join-Path $PSScriptRoot 'bootloader\bin'
  $venv = Join-Path $env:UV_PROJECT_ENVIRONMENT 'Lib\site-packages\PyInstaller\bootloader\Windows-64bit-intel'
  # uv links these files to its cache: a copy over the link would change the cache too
  Remove-Item (Join-Path $venv '*.exe')
  Copy-Item (Join-Path $ours '*.exe') $venv
  $runw = (Select-String (Join-Path $ours 'FONTE.txt') -Pattern '^([0-9a-f]{64})  runw\.exe$').Matches[0].Groups[1].Value
  $got = (Get-FileHash (Join-Path $venv 'runw.exe') -Algorithm SHA256).Hash
  if ($got -ne $runw) { throw "runw.exe in the venv has hash $got, not the $runw of FONTE.txt" }
  $vendor = New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot 'vendor')
  foreach ($p in $Pinned) {
    $file = Join-Path $vendor (Split-Path $p.Url -Leaf)
    if (-not (Test-Path $file) -or (Get-FileHash $file).Hash -ne $p.Sha) {
      Invoke-WebRequest $p.Url -OutFile $file -UseBasicParsing
      $got = (Get-FileHash $file).Hash
      if ($got -ne $p.Sha) { Remove-Item $file; throw "$($p.Url) gave a file of sha256 $got, not $($p.Sha)" }
    }
  }
  Expand-Archive (Join-Path $vendor (Split-Path $Pinned[0].Url -Leaf)) $vendor -Force
  Run 'pyinstaller' { uv run --no-sync pyinstaller --noconfirm --log-level ERROR installer\ritmelli.spec }
  & filter\apo\check_version.ps1 -Folder dist\ritmelli\_internal\microfone -Version $Version
  Run 'third_party.py' { uv run --no-sync python installer\third_party.py dist\ritmelli dist\TERCEIROS.txt }
  # the user folder first: .github/actions/inno-setup puts 6.7.3 there, and an older Inno
  # may not append to the uninstall log v0.7.0 left
  $iscc = "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" |
    Where-Object { Test-Path $_ } | Select-Object -First 1
  if (-not $iscc) { throw 'Inno Setup 6 is missing: winget install -e --id JRSoftware.InnoSetup' }
  $options = "/DVersion=$Version", "/DApp=$((Resolve-Path dist\ritmelli).Path)", "/O$((Resolve-Path dist).Path)"
  if ($Channel -eq 'test') { $options += '/DTestBuild' }
  Run 'ISCC' { & $iscc /Q @options installer\ritmelli.iss }
} finally { Pop-Location }
