from django.db import models
from django.conf import settings

class Cliente(models.Model):
    nombre=models.CharField(max_length=100)
    telefono=models.CharField(max_length=30,blank=True)
    def __str__(self): return self.nombre

class Vehiculo(models.Model):
    cliente=models.ForeignKey(Cliente,on_delete=models.PROTECT)
    matricula=models.CharField(max_length=15,unique=True)
    modelo=models.CharField(max_length=80)
    def __str__(self): return f'{self.matricula} · {self.modelo}'

class Pieza(models.Model):
    nombre=models.CharField(max_length=100,unique=True)
    stock=models.PositiveIntegerField(default=0)
    minimo=models.PositiveIntegerField(default=2)
    def __str__(self): return self.nombre

class Orden(models.Model):
    vehiculo=models.ForeignKey(Vehiculo,on_delete=models.PROTECT)
    mecanico=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    averia=models.CharField(max_length=100)
    horas=models.DecimalField(max_digits=5,decimal_places=2,default=0)
    cerrada=models.BooleanField(default=False)
    creada=models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'Orden {self.pk} · {self.vehiculo}'

class Consumo(models.Model):
    orden=models.ForeignKey(Orden,on_delete=models.PROTECT,related_name='consumos')
    pieza=models.ForeignKey(Pieza,on_delete=models.PROTECT)
    cantidad=models.PositiveIntegerField()
