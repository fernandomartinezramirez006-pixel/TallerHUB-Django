# TallerHub | Entrega final (borrador verificable)
Intranet académica de un taller mecánico. Django + PostgreSQL + Redis + MongoDB + Neo4j. No se incluye código anterior porque los ZIP aportados solo contienen documentación. El sistema se ha reconstruido a partir de la propuesta. No hay Docker ni dependencias Django en el entorno de generación; la ejecución integral está pendiente. No subir a Moodle hasta verificarla.

## Arranque (Docker Desktop con Compose v2)
Desde la carpeta raíz, copiar `.env.example` a `.env` (`cp .env.example .env` o `Copy-Item .env.example .env` en PowerShell). Los valores son exclusivamente de demostración local.
```
docker compose up --build -d
docker compose ps
docker compose exec web python manage.py demo
docker compose exec web python manage.py poblar
docker compose logs -f web
```
`poblar` (opcional) carga volumen ficticio en las cuatro bases: 33 clientes, 60 vehículos, 28 piezas, unas 120 órdenes repartidas en cinco meses (las cerradas descuentan stock con la misma transacción que la web), fichas de revisión y actividad en MongoDB, y reconstruye el grafo de Neo4j. Añade los mecánicos `lucia`, `javier`, `marta` y `pablo` con la misma contraseña de prueba. No duplica datos si se vuelve a ejecutar (`--forzar` añade otra tanda).
Abrir http://localhost:8000. Usuarios `admin`, `recepcion`, `mecanico`; contraseña de prueba `TallerDemo2026!`. El OTP de seis cifras aparece en la terminal de logs, dura 120 s y se consume al verificarlo. Esto es un canal simulado, no un segundo factor seguro de producción. Ctrl+C sale del seguimiento de logs sin parar el servicio. El administrador gestiona piezas, clientes y vehículos en `/admin/`; recepción crea clientes/vehículos y órdenes; el mecánico asignado cierra órdenes. La versión básica registra una pieza (con cantidad) y horas por orden; múltiples líneas quedan como mejora.

## Pruebas y demostración
```
docker compose exec web python manage.py test taller
docker compose exec redis redis-cli --scan --pattern '*stock*'
docker compose exec redis redis-cli TTL tallerhub:1:stock
docker compose exec redis redis-cli --scan --pattern 'otp:*'
docker compose exec redis redis-cli TTL otp:1
docker compose exec mongo mongosh tallerhub --eval 'db.actividad.find().limit(5).toArray()'
docker compose exec mongo mongosh tallerhub --eval 'db.revisiones.find().toArray()'
docker compose exec mongo mongosh tallerhub --eval 'db.actividad.aggregate([{$group:{_id:"$accion",total:{$sum:1}}}]).toArray()'
docker compose exec web python manage.py reconstruir_grafo
```
El id del OTP depende del usuario, usar la clave real devuelta por SCAN. Neo4j Browser: http://localhost:7474, usuario neo4j, contraseña NEO4J_PASSWORD de .env; ejecutar `MATCH (m:Modelo)-[r:PRESENTA]->(a:Averia)-[s:USA]->(p:Pieza) RETURN m,r,a,s,p LIMIT 25`. SQL: `docker compose exec postgres psql -U tallerhub -d tallerhub -c 'SELECT id, nombre, stock FROM taller_pieza;'`.

`docker compose down` conserva volúmenes; `down -v` los destruye (solo para reiniciar los datos ficticios). No publicar puertos ni credenciales de este laboratorio. Los servicios MongoDB/Redis usan red privada sin autenticación individual en esta demo.

## Archivos
- `taller/models.py`, `forms.py`, `views.py`, `templates/`: aplicación y SQL.
- `taller/services.py`: caché, OTP, MongoDB, Cypher, cierre atómico.
- `taller/management/commands/`: carga y reconstrucción.
- `taller/tests.py`: tres pruebas SQL; ejecución pendiente.
- `docs/`: memoria, diapositivas, guion y plan de verificación.

## Interfaz React

El frontend usa React 18 y Vite. Docker compila los recursos estáticos en una fase Node y los copia al contenedor Django. No hace falta iniciar un servidor Node aparte. Django sigue gestionando rutas, formularios, CSRF, permisos y operaciones de las cuatro bases de datos. `page()` prepara datos JSON mediante `json_script`; los componentes React los muestran. Los formularios Django se conservan (validación y mensajes originales). Los filtros de órdenes y stock y el control de visibilidad de contraseña usan `useState`. No hay API REST nueva ni React Router: se conserva la navegación Django.

Para actualizar una instalación existente, copia los archivos modificados sobre la carpeta original (conserva `.env` y el mismo nombre de proyecto Compose), y ejecuta `docker compose up --build -d`. Si faltan usuarios: `docker compose exec web python manage.py demo`. Si la contraseña del admin no coincide: `docker compose exec web python manage.py changepassword admin`. Para ver OTP: `docker compose logs -f --tail=30 web`. MongoDB usa `--quiet`, healthcheck cada 30 segundos y rotación de logs. No uses `down -v` si quieres conservar datos.

La interfaz se ha renovado sin cambiar modelos ni migraciones. La memoria y presentación anteriores requieren actualizar la descripción del frontend antes de la entrega final. Verifica el arranque real y las funcionalidades antes de afirmar que están probadas.
