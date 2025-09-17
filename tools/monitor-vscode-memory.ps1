# Monitor VS Code memory usage and write a simple log
# Usage: .\monitor-vscode-memory.ps1 -DurationMinutes 60 -IntervalSeconds 60
param(
    [int]$DurationMinutes = 60,
    [int]$IntervalSeconds = 60,
    [string]$OutFile = "logs\vscode_memory_monitor.csv"
)

$end = (Get-Date).AddMinutes($DurationMinutes)
if (-not (Test-Path "logs")) { New-Item -ItemType Directory -Path "logs" | Out-Null }
"Timestamp,ProcessName,Id,WorkingSetMB,PrivateMB,CPU" | Out-File -FilePath $OutFile -Encoding utf8

while ((Get-Date) -lt $end) {
    $procs = Get-Process -Name Code -ErrorAction SilentlyContinue
    if ($procs) {
        foreach ($p in $procs) {
            $ws = [math]::Round($p.WorkingSet64 / 1MB, 2)
            $pm = 0
            try { $pm = [math]::Round((Get-Process -Id $p.Id).PrivateMemorySize64 / 1MB, 2) } catch {}
            $cpu = "N/A"
            "$((Get-Date).ToString('o')),$($p.ProcessName),$($p.Id),$ws,$pm,$cpu" | Out-File -FilePath $OutFile -Append -Encoding utf8
        }
    }
    else {
        "$((Get-Date).ToString('o')),NoProcess,0,0,0,0" | Out-File -FilePath $OutFile -Append -Encoding utf8
    }
    Start-Sleep -Seconds $IntervalSeconds
}

Write-Output "Monitoring completed. Log: $OutFile"
