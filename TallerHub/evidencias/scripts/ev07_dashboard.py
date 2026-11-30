from django.db.models import Sum
from taller.models import Orden, Consumo
from taller.services import mongo
print('Actividad por acción (MongoDB, $group):')
for m in mongo.actividad.aggregate([{'$group': {'_id': '$accion', 'total': {'$sum': 1}}}, {'$sort': {'total': -1}}]):
    print(f'  {m["_id"]:<18} {m["total"]}')
print(f'  Total documentos   {mongo.actividad.count_documents({})}')
print('Unidades consumidas por mecánico (SQL):')
for r in Consumo.objects.values('orden__mecanico__username').annotate(total=Sum('cantidad')).order_by('-total'):
    print(f'  {r["orden__mecanico__username"]:<18} {r["total"]}')
print('Horas por mecánico, órdenes cerradas (SQL):')
for r in Orden.objects.filter(cerrada=True).values('mecanico__username').annotate(total=Sum('horas')).order_by('-total'):
    print(f'  {r["mecanico__username"]:<18} {r["total"]}')
