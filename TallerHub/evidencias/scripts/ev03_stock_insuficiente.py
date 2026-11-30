from taller.models import Orden, Pieza, Consumo
from taller.services import close_order
o = Orden.objects.filter(cerrada=False).select_related('vehiculo', 'mecanico').order_by('id').first()
p = Pieza.objects.order_by('id').first()
antes = (p.stock, Consumo.objects.count(), o.cerrada)
print(f'Orden {o.pk} ({o.vehiculo}) abierta={not o.cerrada}')
print(f'Pieza "{p.nombre}": stock={p.stock}')
pedido = p.stock + 5
print(f'Intento de cierre con cantidad={pedido} ...')
try:
    close_order(o.pk, p.pk, pedido, 1, o.mecanico)
    print('RESULTADO: se cerró (NO esperado)')
except ValueError as e:
    print(f'RESULTADO: rechazado -> ValueError("{e}")')
p.refresh_from_db(); o.refresh_from_db()
despues = (p.stock, Consumo.objects.count(), o.cerrada)
print(f'Stock antes/después: {antes[0]} / {despues[0]}')
print(f'Consumos antes/después: {antes[1]} / {despues[1]}')
print(f'Orden cerrada después: {despues[2]}')
print('COMPROBACIÓN:', 'OK, sin cambios' if antes == despues else 'FALLO')
