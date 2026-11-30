from taller.models import Orden
from taller.services import recommend, graph_query
o = Orden.objects.filter(cerrada=False).select_related('vehiculo').order_by('id').first()
n = graph_query('MATCH (n) RETURN labels(n)[0] AS tipo, count(*) AS total ORDER BY tipo')
print('Nodos en el grafo:', ', '.join(f'{r["tipo"]}={r["total"]}' for r in n))
print('Relaciones USA:', graph_query('MATCH ()-[r:USA]->() RETURN count(r) AS t')[0]['t'])
print(f'Orden {o.pk}: modelo="{o.vehiculo.modelo}", avería="{o.averia}"')
print('Piezas sugeridas (Cypher, por frecuencia):')
for r in recommend(o):
    print(f'  {r["nombre"]:<28} frecuencia={r["frecuencia"]}')
