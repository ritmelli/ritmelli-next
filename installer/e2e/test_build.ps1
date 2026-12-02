# The test build that clean_machine.ps1 and machine_setup.ps1 install on a clean machine: its setup, checked
# against build-info.json, its silent install, and the hook it needs. Dot-source it; it dot-sources crossing_photo.ps1.
. "$PSScriptRoot\crossing_photo.ps1"
$Silent = '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART'

# Refuses a PC where Ritmelli is, and gives build-info.json and the path of the setup.
function Get-Build([string]$Build) {
  if ((Test-Path -LiteralPath $Is1) -or (Test-Path -LiteralPath $RitmelliKey) -or (Test-Path "$env:ProgramFiles\Ritmelli*")) {
    throw 'Ritmelli is on this PC: run this on a clean machine'
  }
  Read-Build $Build
}

# build-info.json of the build folder, and the path of its setup, refused when the setup is not the one it names.
function Read-Build([string]$Build) {
  $info = Get-Content -LiteralPath (Join-Path $Build 'build-info.json') -Raw | ConvertFrom-Json
  $name = "Ritmelli-$($info.version)-setup.exe"
  $setup = Join-Path $Build $name
  if ((Get-FileHash -LiteralPath $setup).Hash -ne $info.artifacts.$name.sha256) { throw "$name is not the one in build-info.json" }
  $info, $setup
}

function Install([string]$File, [int]$Expected, [string]$Log, [string]$Dir) {
  $argv = $Silent + "/LOG=`"$Log`""
  if ($Dir) { $argv += "/DIR=`"$Dir`"" }
  $p = Start-Process -FilePath $File -ArgumentList $argv -PassThru
  $null = $p.Handle
  if (-not $p.WaitForExit(600000)) { throw "the setup still runs after 10 min: $Log" }
  if ($p.ExitCode -ne $Expected) { Get-Content -LiteralPath $Log -Tail 30; throw "the setup exited with $($p.ExitCode), not $Expected" }
}

function Set-TestHook {
  New-Item -Path $HookKey -Force | Out-Null
  New-ItemProperty -LiteralPath $HookKey -Name Manifesto -Value 'http://127.0.0.1:8765/v0.900.1/manifest.json' | Out-Null
}

# The hook goes with HKLM\SOFTWARE\Ritmelli, and whatever the setup left there.
function Remove-TestHook {
  Remove-Item -LiteralPath $RitmelliKey -Recurse -Force -ErrorAction SilentlyContinue
}
