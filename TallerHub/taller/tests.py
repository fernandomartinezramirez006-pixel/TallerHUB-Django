from django.test import TestCase
from django.contrib.auth.models import User
from taller.models import Cliente,Vehiculo,Pieza,Orden,Consumo
from taller.services import close_order
class StockTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user('test')
        self.v=Vehiculo.objects.create(cliente=Cliente.objects.create(nombre='Test'),matricula='TEST',modelo='Seat')
        self.p=Pieza.objects.create(nombre='Filtro',stock=4)
        self.o=Orden.objects.create(vehiculo=self.v,mecanico=self.user,averia='Mantenimiento')
    def test_cierre(self):
        close_order(self.o.pk,self.p.pk,2,1,self.user)
        self.p.refresh_from_db(); self.o.refresh_from_db()
        self.assertEqual(self.p.stock,2); self.assertTrue(self.o.cerrada); self.assertEqual(Consumo.objects.count(),1)
    def test_stock_insuficiente(self):
        with self.assertRaises(ValueError): close_order(self.o.pk,self.p.pk,5,1,self.user)
        self.p.refresh_from_db(); self.o.refresh_from_db()
        self.assertEqual(self.p.stock,4); self.assertFalse(self.o.cerrada); self.assertFalse(Consumo.objects.exists())
    def test_cierre_doble(self):
        close_order(self.o.pk,self.p.pk,1,1,self.user)
        with self.assertRaises(ValueError): close_order(self.o.pk,self.p.pk,1,1,self.user)
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,3)
