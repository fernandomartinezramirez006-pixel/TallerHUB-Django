"""Adaptadores pequeños: SQL manda; Redis, Mongo y Neo4j complementan."""
import os, secrets, hmac, hashlib, time, logging
from datetime import datetime, timezone
from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from pymongo import MongoClient
from neo4j import GraphDatabase
from redis import Redis
from .models import Pieza, Orden, Consumo
log=logging.getLogger(__name__)
redis=Redis(host='redis',decode_responses=True,socket_timeout=2)
mongo=MongoClient('mongodb://mongo:27017',serverSelectionTimeoutMS=2000).tallerhub

def otp_digest(code):
    return hmac.new(settings.SECRET_KEY.encode(),code.encode(),hashlib.sha256).hexdigest()

def create_otp(user_id):
    code=f'{secrets.randbelow(1000000):06d}'
    with redis.pipeline() as p:
        p.hset(f'otp:{user_id}',mapping={'digest':otp_digest(code),'attempts':0})
        p.expire(f'otp:{user_id}',120)
        p.execute()
    return code

def verify_otp(user_id, code):
    # Atomic check, decrement and consumption: no simultaneous reuse.
    return bool(redis.eval('''local k=KEYS[1]
      if redis.call('EXISTS',k)==0 then return 0 end
      if redis.call('HGET',k,'digest')==ARGV[1] then redis.call('DEL',k); return 1 end
      if redis.call('HINCRBY',k,'attempts',1)>=3 then redis.call('DEL',k) end
      return 0''',1,f'otp:{user_id}',otp_digest(code)))

def stock_list():
    start=time.perf_counter(); data=cache.get('stock'); hit=data is not None
    if not hit:
        data=list(Pieza.objects.order_by('nombre').values('id','nombre','stock','minimo'))
        cache.set('stock',data,60)
    return data,hit,round((time.perf_counter()-start)*1000,3)

def invalidate_stock():
    try: cache.delete('stock')
    except Exception: log.exception('No se pudo invalidar; TTL limita el desfase')

def event(user, action, **details):
    try: mongo.actividad.insert_one({'usuario_id':user.pk,'usuario':user.username,'accion':action,'fecha':datetime.now(timezone.utc),'detalle':details})
    except Exception: log.exception('Evento no registrado')

def graph_query(query, **params):
    with GraphDatabase.driver('bolt://neo4j:7687',auth=('neo4j',os.environ.get('NEO4J_PASSWORD','')),connection_timeout=3) as driver:
        with driver.session() as session: return [r.data() for r in session.run(query,**params)]

def project_consumo(consumo_id):
    c=Consumo.objects.select_related('orden__vehiculo','pieza').get(pk=consumo_id)
    graph_query('''MERGE (v:Modelo {nombre:$modelo}) MERGE (a:Averia {nombre:$averia})
      MERGE (p:Pieza {id:$pieza}) SET p.nombre=$nombre
      MERGE (v)-[:PRESENTA]->(a)
      MERGE (a)-[:USA {consumo_id:$cid}]->(p)''',modelo=c.orden.vehiculo.modelo,averia=c.orden.averia,pieza=c.pieza_id,nombre=c.pieza.nombre,cid=c.pk)

def recommend(orden):
    return graph_query('''MATCH (:Modelo {nombre:$modelo})-[:PRESENTA]->(a:Averia {nombre:$averia})-[r:USA]->(p:Pieza)
       RETURN p.id AS id,p.nombre AS nombre,count(r) AS frecuencia ORDER BY frecuencia DESC,nombre LIMIT 5''',modelo=orden.vehiculo.modelo,averia=orden.averia)

def after_close(ids,user,orden_id):
    invalidate_stock()
    for cid in ids:
        try: project_consumo(cid)
        except Exception: log.exception('Grafo pendiente; ejecutar reconstruir_grafo')
    event(user,'cerrar_orden',orden_id=orden_id)

@transaction.atomic
def close_order(orden_id,pieza_id,cantidad,horas,user):
    if cantidad <= 0 or horas < 0: raise ValueError('Cantidad u horas no válidas')
    orden=Orden.objects.select_for_update().get(pk=orden_id)
    if orden.cerrada: raise ValueError('La orden ya está cerrada')
    pieza=Pieza.objects.select_for_update().get(pk=pieza_id)
    if pieza.stock<cantidad: raise ValueError('Stock insuficiente')
    pieza.stock-=cantidad; pieza.save(update_fields=['stock'])
    c=Consumo.objects.create(orden=orden,pieza=pieza,cantidad=cantidad)
    orden.horas=horas; orden.cerrada=True; orden.save(update_fields=['horas','cerrada'])
    transaction.on_commit(lambda:after_close([c.pk],user,orden_id))
