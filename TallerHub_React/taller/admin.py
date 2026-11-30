from django.contrib import admin
from django.db import transaction
from .models import Cliente,Vehiculo,Pieza,Orden,Consumo
from .services import invalidate_stock
admin.site.register(Cliente)
admin.site.register(Vehiculo)
@admin.register(Pieza)
class PiezaAdmin(admin.ModelAdmin):
    list_display=('nombre','stock','minimo')
    def save_model(self,request,obj,form,change):
        super().save_model(request,obj,form,change); transaction.on_commit(invalidate_stock)
    def has_delete_permission(self,request,obj=None): return False
