# Run one HSPICE netlist hidden in the background, each run in its own results\run_<timestamp> folder.
# Usage: powershell -File run_hspice.ps1 -Netlist <path.sp> [-Tag name] [-TimeoutSec 600]
# Prints: RUN_DIR=..., PID=..., STATUS=ok|error|timeout, and error/warning lines from the .lis.
param(
    [Parameter(Mandatory = $true)][string]$Netlist,
    [string]$Tag = '',
    [int]$TimeoutSec = 900
)
$ErrorActionPreference = 'Stop'
# HSPICE install folder: environment variable HSPICE_HOME, otherwise derived from hspice.exe on PATH (<home>\WIN64\hspice.exe)
$installDir = $env:HSPICE_HOME
if (-not $installDir) {
    $cmd = Get-Command hspice.exe -ErrorAction SilentlyContinue
    if (-not $cmd) { throw 'Set HSPICE_HOME to the HSPICE install folder (the one that contains WIN64\hspice.exe).' }
    $installDir = Split-Path (Split-Path $cmd.Source -Parent) -Parent
}
$hspiceExe = Join-Path $installDir 'WIN64\hspice.exe'
$env:installdir = $installDir

$netPath = (Resolve-Path $Netlist).Path
$projectDir = Split-Path $netPath -Parent
$base = [IO.Path]::GetFileNameWithoutExtension($netPath)
$hw1 = Split-Path $PSScriptRoot -Parent
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss_fff'
$runName = 'run_' + $stamp + $(if ($Tag) { '_' + $Tag } else { '_' + $base })
$runDir = Join-Path $hw1 "results\$runName"
New-Item -ItemType Directory -Path $runDir -Force | Out-Null
Copy-Item $netPath (Join-Path $runDir ($base + '.sp'))
$outputPrefix = Join-Path $runDir $base

$p = Start-Process -FilePath $hspiceExe `
    -ArgumentList ('-i "{0}" -o "{1}"' -f $netPath, $outputPrefix) `
    -WorkingDirectory $projectDir -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $runDir 'stdout.log') `
    -RedirectStandardError (Join-Path $runDir 'stderr.log') -PassThru
$p.Id | Set-Content (Join-Path $runDir 'process.pid')
Write-Output "RUN_DIR=$runDir"
Write-Output "PID=$($p.Id)"

# hspice.exe hands the job to hspice.com; wait until the .lis says the job ended.
$lis = $outputPrefix + '.lis'
$deadline = (Get-Date).AddSeconds($TimeoutSec)
$status = 'timeout'
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 700
    if (Test-Path $lis) {
        $tail = Get-Content $lis -Tail 40 -ErrorAction SilentlyContinue | Out-String
        # the final license summary is the last thing HSPICE writes, for good and aborted jobs alike
        if ($tail -match 'total license checkout elapse time' -or $tail -match 'job total runtime') {
            $all = Get-Content $lis -Raw
            if ($all -match 'job aborted') { $status = 'error' } else { $status = 'ok' }
            break
        }
    }
    elseif ($p.HasExited -and -not (Get-Process hspice -ErrorAction SilentlyContinue)) {
        Start-Sleep -Seconds 2
        if (-not (Test-Path $lis)) { $status = 'error'; break }
    }
}
$errs = @()
if (Test-Path $lis) {
    $errs = Select-String -Path $lis -Pattern '\*\*error\*\*|\*\*warning\*\*|job aborted' | Select-Object -First 25 | ForEach-Object { $_.Line.Trim() }
    if ($errs | Where-Object { $_ -match '\*\*error\*\*' }) { $status = 'error' }
}
Write-Output "STATUS=$status"
$errs | ForEach-Object { Write-Output "LIS: $_" }
