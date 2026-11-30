from django.contrib.auth.models import User
from taller.models import Orden
from taller.services import mongo
u = User.objects.get(username='mecanico'); o = Orden.objects.order_by('id').first()
doc = {'orden_id': o.pk, 'autor_id': u.pk, 'nota': 'Evidencia CRUD: revisar pastillas de freno', 'estado': 'pendiente'}
r = mongo.revisiones.insert_one(doc); f = {'_id': r.inserted_id, 'autor_id': u.pk}
print(f'CREATE  insert_one -> _id={r.inserted_id}')
print(f'READ    find       -> {mongo.revisiones.find_one(f, {"_id": 0})}')
m = mongo.revisiones.update_one(f, {'$set': {'estado': 'revisado'}})
print(f'UPDATE  update_one -> modificados={m.modified_count}; estado={mongo.revisiones.find_one(f)["estado"]}')
otro = User.objects.get(username='recepcion')
x = mongo.revisiones.delete_one({'_id': r.inserted_id, 'autor_id': otro.pk})
print(f'DELETE por otro usuario (filtro incluye autor) -> borrados={x.deleted_count}')
x = mongo.revisiones.delete_one(f)
print(f'DELETE por el autor -> borrados={x.deleted_count}; ¿sigue existiendo? {mongo.revisiones.count_documents(f) > 0}')
