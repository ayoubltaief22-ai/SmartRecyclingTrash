# Libere le port USB de la carte (tue les processus mpremote Python restants).
$procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -and $_.CommandLine -match 'mpremote' }
if (-not $procs) {
    Write-Host "Aucun mpremote en cours — port serie probablement libre."
    exit 0
}
foreach ($p in $procs) {
    Write-Host "Arret PID $($p.ProcessId): $($p.CommandLine.Substring(0, [Math]::Min(80, $p.CommandLine.Length)))..."
    Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
}
Write-Host "OK — relancez la capture."