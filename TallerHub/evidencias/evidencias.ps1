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

Get-ChildItem $out -Filter *.txt -ErrorAction SilentlyContinue | Remove-Item
"Ejecutado: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  Equipo: $env:COMPUTERNAME" | Set-Content (Join-Path $out '00-info.txt') -Encoding UTF8
cmd /c "docker version --format ""Docker {{.Server.Version}}"" 2>&1" | Add-Content (Join-Path $out '00-info.txt') -Encoding UTF8
cmd /c "docker compose version 2>&1" | Add-Content (Join-Path $out '00-info.txt') -Encoding UTF8

Write-Host "Construyendo y arrancando (la primera vez tarda varios minutos)..." -ForegroundColor Yellow
cmd /c "docker compose up --build -d --wait 2>&1" | Set-Content (Join-Path $out '00-build.log') -Encoding UTF8
EsperarWeb
Paso '00-demo.txt' 'docker compose exec -T web python manage.py demo'

Paso '01-arranque.txt' 'docker compose ps --format "table {{.Service}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"'
Paso '01-arranque.txt' 'docker compose exec -T web python manage.py showmigrations taller'
Paso '02-tests.txt' 'docker compose exec -T web python manage.py test taller -v 2'
Py '03-stock-insuficiente.txt' 'ev03_stock_insuficiente.py'
Py '04-cache.txt' 'ev04_cache.py'
Paso '04-cache.txt' 'docker compose exec -T redis redis-cli --scan --pattern "*stock*"'
Paso '04-cache.txt' 'docker compose exec -T redis redis-cli TTL tallerhub:1:stock'
Py '05-otp.txt' 'ev05_otp.py'
Py '05b-otp-caducidad.txt' 'ev05b_otp_caducidad.py'
Py '06-crud.txt' 'ev06_crud.py'
Py '07-dashboard.txt' 'ev07_dashboard.py'
Paso '07-dashboard.txt' 'docker compose exec -T mongo mongosh tallerhub --quiet --eval "db.actividad.aggregate([{$group:{_id:''$accion'',total:{$sum:1}}},{$sort:{total:-1}}]).forEach(d=>print(d._id.padEnd(18),d.total))"'
Py '08-grafo.txt' 'ev08_grafo.py'
$cy = 'MATCH (m:Modelo)-[:PRESENTA]->(a:Averia)-[r:USA]->(p:Pieza) RETURN m.nombre AS modelo, a.nombre AS averia, p.nombre AS pieza, count(r) AS usos ORDER BY usos DESC LIMIT 8'
Paso '08-grafo.txt' "docker compose exec -T neo4j cypher-shell -u neo4j -p $neo `"$cy`"" "docker compose exec -T neo4j cypher-shell -u neo4j -p ******** `"$cy`""
Py '09-roles.txt' 'ev09_roles.py'
Py '10-persistencia.txt' 'ev10_conteo.py'
Paso '10-persistencia.txt' 'docker compose down'
Paso '10-persistencia.txt' 'docker compose up -d --wait'
EsperarWeb
Py '10-persistencia.txt' 'ev10_conteo.py'

Write-Host "`nListo. Salidas guardadas en evidencias\salidas" -ForegroundColor Green
