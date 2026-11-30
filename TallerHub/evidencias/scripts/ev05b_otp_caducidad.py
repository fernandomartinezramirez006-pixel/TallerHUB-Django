import time
from django.contrib.auth.models import User
from taller.services import create_otp, verify_otp, redis
u = User.objects.get(username='mecanico'); k = f'otp:{u.pk}'
code = create_otp(u.pk)
inicio = time.time()
print(f'Código generado para "{u.username}" (clave {k}); TTL inicial = {redis.ttl(k)} s')
for espera in (30, 60, 90, 115):
    time.sleep(espera - (time.time() - inicio))
    print(f'  t = {espera:>3} s -> TTL = {redis.ttl(k):>3} s, ¿existe la clave? {bool(redis.exists(k))}')
time.sleep(max(0, 122 - (time.time() - inicio)))
print(f'  t = 122 s -> TTL = {redis.ttl(k)} (-2 = la clave ya no existe)')
print(f'Verificar el código correcto tras la caducidad -> {verify_otp(u.pk, code)}   (rechazado: caducado)')
