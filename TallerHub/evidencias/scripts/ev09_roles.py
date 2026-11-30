from django.test import Client
from django.contrib.auth.models import User
from taller.models import Orden
o = Orden.objects.filter(cerrada=False).order_by('id').first()
def peticion(usuario, metodo, url, datos=None):
    c = Client(); c.force_login(User.objects.get(username=usuario))
    r = getattr(c, metodo)(url, datos or {})
    print(f'  {usuario:<10} {metodo.upper():<4} {url:<16} -> HTTP {r.status_code} {r.content.decode()[:40] if r.status_code == 403 else ""}')
print('Recepción intenta cerrar una orden:'); peticion('recepcion', 'post', f'/orden/{o.pk}/', {'cantidad': 1, 'horas': 1})
print('Mecánico intenta crear una orden:');   peticion('mecanico', 'get', '/orden/nueva/')
print('Mecánico intenta ver el dashboard:');  peticion('mecanico', 'get', '/dashboard/')
print('Recepción abre "nueva orden" (permitido):'); peticion('recepcion', 'get', '/orden/nueva/')
