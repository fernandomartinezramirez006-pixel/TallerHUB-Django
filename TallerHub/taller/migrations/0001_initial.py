from django.db import migrations, models
from django.conf import settings
import django.db.models.deletion as d
class Migration(migrations.Migration):
    initial=True
    dependencies=[migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
        migrations.CreateModel(name='Cliente',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),('nombre',models.CharField(max_length=100)),('telefono',models.CharField(blank=True,max_length=30))]),
        migrations.CreateModel(name='Vehiculo',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),('matricula',models.CharField(max_length=15,unique=True)),('modelo',models.CharField(max_length=80)),('cliente',models.ForeignKey(on_delete=d.PROTECT,to='taller.cliente'))]),
        migrations.CreateModel(name='Pieza',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),('nombre',models.CharField(max_length=100,unique=True)),('stock',models.PositiveIntegerField(default=0)),('minimo',models.PositiveIntegerField(default=2))]),
        migrations.CreateModel(name='Orden',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),('averia',models.CharField(max_length=100)),('horas',models.DecimalField(max_digits=5,decimal_places=2,default=0)),('cerrada',models.BooleanField(default=False)),('creada',models.DateTimeField(auto_now_add=True)),('vehiculo',models.ForeignKey(on_delete=d.PROTECT,to='taller.vehiculo')),('mecanico',models.ForeignKey(on_delete=d.PROTECT,to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name='Consumo',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),('cantidad',models.PositiveIntegerField()),('orden',models.ForeignKey(on_delete=d.PROTECT,related_name='consumos',to='taller.orden')),('pieza',models.ForeignKey(on_delete=d.PROTECT,to='taller.pieza'))]),
    ]
