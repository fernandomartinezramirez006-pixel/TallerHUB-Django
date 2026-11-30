from django.core.management.base import BaseCommand
from django.contrib.auth.models import User,Group,Permission
from taller.models import Cliente,Vehiculo,Pieza,Orden,Consumo
from taller.services import invalidate_stock
from django.core.management import call_command
class Command(BaseCommand):
    help='Carga datos ficticios sin duplicar registros'
    def handle(self,*args,**kwargs):
        for name,group in [('admin','Admin'),('mecanico','Mecanico'),('recepcion','Recepcion')]:
            g,_=Group.objects.get_or_create(name=group)
            u,created=User.objects.get_or_create(username=name)
            if created: u.set_password('TallerDemo2026!'); u.is_staff=name!='mecanico'; u.is_superuser=name=='admin'; u.save()
            u.groups.add(g)
            if group=='Recepcion': g.permissions.add(*Permission.objects.filter(content_type__app_label='taller',codename__in=['add_cliente','change_cliente','view_cliente','add_vehiculo','change_vehiculo','view_vehiculo']))
        c,_=Cliente.objects.get_or_create(nombre='Cliente de prueba')
        v,_=Vehiculo.objects.get_or_create(matricula='1234ABC',defaults={'cliente':c,'modelo':'Seat Ibiza'})
        p,_=Pieza.objects.get_or_create(nombre='Filtro de aceite',defaults={'stock':12,'minimo':2})
        Pieza.objects.get_or_create(nombre='Aceite 5W30',defaults={'stock':20,'minimo':5})
        m=User.objects.get(username='mecanico')
        old=Orden.objects.filter(vehiculo=v,mecanico=m,averia='Mantenimiento',cerrada=True).first()
        if old is None:
            old=Orden.objects.create(vehiculo=v,mecanico=m,averia='Mantenimiento',cerrada=True,horas=1)
            Consumo.objects.create(orden=old,pieza=p,cantidad=1)
        if not Orden.objects.filter(vehiculo=v,mecanico=m,averia='Mantenimiento',cerrada=False).exists():
            Orden.objects.create(vehiculo=v,mecanico=m,averia='Mantenimiento')
        invalidate_stock(); call_command('reconstruir_grafo')
        self.stdout.write(self.style.SUCCESS('Usuarios y datos de demostración disponibles'))
