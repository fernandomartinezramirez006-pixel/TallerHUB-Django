$ErrorActionPreference = 'Continue'
Set-Location (Split-Path $PSScriptRoot -Parent)
chcp 65001 > $null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$out = Join-Path $PSScriptRoot 'salidas'
New-Item -ItemType Directory -Force $out | Out-Null

$neo = (Get-Content .env | Where-Object { $_ -like 'NEO4J_PASSWORD=*' }) -replace '^NEO4J_PASSWORD=',''

function Paso($archivo, $comando, $mostrar = $null) {
    if (-not $mostrar) { $mostrar = $comando }
    $f = Join-Path $out $archivo
    Write-Host "`n>> $mostrar" -ForegroundColor Cyan
    $res = cmd /c "$comando 2>&1"
    $res | ForEach-Object { Write-Host $_ }
    Add-Content -Path $f -Value ("PS TallerHub> " + $mostrar) -Encoding UTF8
    Add-Content -Path $f -Value $res -Encoding UTF8
    Add-Content -Path $f -Value "" -Encoding UTF8
}
function EsperarWeb {
    for ($i = 0; $i -lt 60; $i++) {
        cmd /c "docker compose exec -T web python manage.py migrate --check >nul 2>&1"
        if ($LASTEXITCODE -eq 0) { return }
        Start-Sleep -Seconds 3
    }
    Write-Host "Aviso: la web tarda en responder" -ForegroundColor Red
}
function Py($archivo, $script) {
    Paso $archivo "docker compose exec -T web sh -c `"python manage.py shell < evidencias/scripts/$script`""
}

foreach ($n in '07-dashboard.txt','08-grafo.txt','10-persistencia.txt') { Remove-Item (Join-Path $out $n) -ErrorAction SilentlyContinue }
Write-Host "Cargando datos con poblar..." -ForegroundColor Yellow
Paso '00-poblar.txt' 'docker compose exec -T web python manage.py poblar'
Py '07-dashboard.txt' 'ev07_dashboard.py'
Paso '07-dashboard.txt' 'docker compose exec -T mongo mongosh tallerhub --quiet --eval "db.actividad.aggregate([{$group:{_id:''$accion'',total:{$sum:1}}},{$sort:{total:-1}}]).forEach(d=>print(d._id.padEnd(18),d.total))"'
Py '08-grafo.txt' 'ev08_grafo.py'
$cy = 'MATCH (m:Modelo)-[:PRESENTA]->(a:Averia)-[r:USA]->(p:Pieza) RETURN m.nombre AS modelo, a.nombre AS averia, p.nombre AS pieza, count(r) AS usos ORDER BY usos DESC LIMIT 8'
Paso '08-grafo.txt' "docker compose exec -T neo4j cypher-shell -u neo4j -p $neo `"$cy`"" "docker compose exec -T neo4j cypher-shell -u neo4j -p ******** `"$cy`""
Py '10-persistencia.txt' 'ev10_conteo.py'
Paso '10-persistencia.txt' 'docker compose down'
Paso '10-persistencia.txt' 'docker compose up -d --wait'
EsperarWeb
Py '10-persistencia.txt' 'ev10_conteo.py'

Write-Host "`nListo. Salidas guardadas en evidencias\salidas" -ForegroundColor Green
