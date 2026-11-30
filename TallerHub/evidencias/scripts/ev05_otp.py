from django.contrib.auth.models import User
from taller.services import create_otp, verify_otp, redis
u = User.objects.get(username='recepcion'); k = f'otp:{u.pk}'
code = create_otp(u.pk)
print(f'Código generado para "{u.username}" (clave {k})')
print(f'  Contenido en Redis : {redis.hgetall(k)}   <- solo el HMAC, no el código')
print(f'  TTL                : {redis.ttl(k)} s')
for i in range(1, 4):
    print(f'  Intento {i} con código erróneo -> {verify_otp(u.pk, "000000")}')
print(f'  Código correcto tras 3 fallos   -> {verify_otp(u.pk, code)}   (bloqueado)')
print(f'  ¿Existe la clave? {bool(redis.exists(k))}')
code = create_otp(u.pk)
print('Nuevo código generado')
print(f'  Primer uso del código correcto  -> {verify_otp(u.pk, code)}')
print(f'  Segundo uso del mismo código    -> {verify_otp(u.pk, code)}   (no reutilizable)')
