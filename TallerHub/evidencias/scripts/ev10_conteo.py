from taller.models import Cliente, Vehiculo, Pieza, Orden, Consumo
from taller.services import mongo, graph_query, redis
print(f'PostgreSQL: clientes={Cliente.objects.count()} vehiculos={Vehiculo.objects.count()} piezas={Pieza.objects.count()} ordenes={Orden.objects.count()} consumos={Consumo.objects.count()}')
print(f'MongoDB   : actividad={mongo.actividad.count_documents({})} revisiones={mongo.revisiones.count_documents({})}')
print(f'Neo4j     : nodos={graph_query("MATCH (n) RETURN count(n) AS t")[0]["t"]} relaciones={graph_query("MATCH ()-[r]->() RETURN count(r) AS t")[0]["t"]}')
print(f'Redis     : claves={redis.dbsize()}')
