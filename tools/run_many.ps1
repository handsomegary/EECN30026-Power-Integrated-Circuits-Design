param([Parameter(Mandatory=$true)][string]$Netlists, [int]$TimeoutSec = 3600)
$list = $Netlists -split "," | ForEach-Object { $_.Trim() } | Where-Object { $_ }
# Launch several HSPICE runs concurrently (each via run_hspice.ps1, hidden, own run folder), then wait and check.
$runs = @()
foreach ($n in $list) {
    $o = & (Join-Path $PSScriptRoot 'run_hspice.ps1') -Netlist $n
    $run = ($o | Where-Object { $_ -like 'RUN=*' }) -replace '^RUN=',''
    $procId = [int](($o | Where-Object { $_ -like 'PID=*' }) -replace '^PID=','')
    $runs += [pscustomobject]@{Run=$run; Pid=$procId}
}
foreach ($r in $runs) { try { Wait-Process -Id $r.Pid -Timeout $TimeoutSec -ErrorAction Stop } catch {} }
foreach ($r in $runs) { Write-Output "== $($r.Run)"; & python -I (Join-Path $PSScriptRoot 'check_run.py') $r.Run }
