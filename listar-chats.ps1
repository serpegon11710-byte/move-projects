param (
    [string]$Editor = "Code" # Por defecto usará Code si no se le pasa nada
)

# Validamos qué ruta usar según el parámetro
if ($Editor -eq "Cursor") {
    $targetPath = "$env:APPDATA\Cursor\User\workspaceStorage"
    $titleColor = "Magenta"
} else {
    $targetPath = "$env:APPDATA\Code\User\workspaceStorage"
    $titleColor = "Cyan"
}

Write-Host "=== BUSCANDO HISTORIAL DE: $Editor ===" -ForegroundColor $titleColor
Write-Host "Ruta base: $targetPath`n" -ForegroundColor Gray

if (-not (Test-Path $targetPath)) {
    Write-Host "No se encontró la carpeta de almacenamiento para $Editor." -ForegroundColor Red
} else {
    cd $targetPath
    Get-ChildItem -Directory | ForEach-Object {
        $dbPath = Join-Path $_.FullName "state.vscdb"
        if (Test-Path $dbPath) {
            $content = Get-Content -Path $dbPath -Raw -ErrorAction SilentlyContinue
            if ($content -match 'file:///(?<path>[^"\s]+)') {
                $projectPath = $Matches['path'] -replace '%20', ' '
                Write-Host "--------------------------------------------------" -ForegroundColor $titleColor
                Write-Host "PROYECTO:      $projectPath" -ForegroundColor Green
                Write-Host "CARPETA HASH:  $($_.Name)"
                Write-Host "RUTA ABSOLUTA: $($_.FullName)" -ForegroundColor White
            }
        }
    }
}

# Pausa para el doble clic
Write-Host "`nPresiona cualquier tecla para salir..." -ForegroundColor Gray
$null = [System.Console]::ReadKey()