from taller.services import stock_list, invalidate_stock, redis
invalidate_stock()
print('1) Se invalida la clave "stock" para empezar de cero')
d, hit, ms = stock_list(); print(f'2) Primera lectura : {"HIT" if hit else "MISS"}  ({ms} ms, {len(d)} piezas leídas de PostgreSQL)')
d, hit, ms = stock_list(); print(f'3) Segunda lectura : {"HIT" if hit else "MISS"}  ({ms} ms, servido desde Redis)')
print(f'4) TTL de tallerhub:1:stock = {redis.ttl("tallerhub:1:stock")} s')
invalidate_stock(); print(f'5) Tras invalidar (como al cerrar una orden): TTL = {redis.ttl("tallerhub:1:stock")}  (-2 = la clave ya no existe)')
d, hit, ms = stock_list(); print(f'6) Siguiente lectura: {"HIT" if hit else "MISS"}  (vuelve a leer SQL)')
