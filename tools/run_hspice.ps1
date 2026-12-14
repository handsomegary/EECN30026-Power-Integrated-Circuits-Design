param(
    [Parameter(Mandatory = $true)][string]$Netlist,
    [switch]$Wait,
    [int]$TimeoutSec = 3600
)
# Launch Windows HSPICE (WIN64\hspice.exe directly, hidden, no -Wait on Start-Process).
# Each run gets its own results\run_yyyyMMdd_HHmmss_fff folder with process.pid.
$ErrorActionPreference = 'Stop'
$exe = Join-Path $env:HSPICE_HOME 'WIN64\hspice.exe'
$env:installdir = $env:HSPICE_HOME
$net = (Resolve-Path $Netlist).Path
$proj = Split-Path $net -Parent
$name = [IO.Path]::GetFileNameWithoutExtension($net)
$run = Join-Path $proj ('results\run_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff') + '_' + $name)
New-Item -ItemType Directory -Force $run | Out-Null
Copy-Item $net (Join-Path $run ($name + '.sp'))
$p = Start-Process -FilePath $exe -ArgumentList ('-i "{0}" -o "{1}"' -f $net, (Join-Path $run $name)) `
    -WorkingDirectory $proj -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $run 'stdout.log') -RedirectStandardError (Join-Path $run 'stderr.log') -PassThru
$p.Id | Set-Content (Join-Path $run 'process.pid')
if ($Wait) {
    try { Wait-Process -Id $p.Id -Timeout $TimeoutSec -ErrorAction Stop } catch { Write-Output "TIMEOUT_OR_GONE: $($_.Exception.Message)" }
    & python -I (Join-Path $PSScriptRoot 'check_run.py') $run
}
Write-Output "RUN=$run"
Write-Output "PID=$($p.Id)"
