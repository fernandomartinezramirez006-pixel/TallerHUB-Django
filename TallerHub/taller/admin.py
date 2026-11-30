from django.contrib import admin
from django.db import transaction
from .models import Cliente,Vehiculo,Pieza,Orden,Consumo
from .services import invalidate_stock


class VehiculoInline(admin.TabularInline):
    model=Vehiculo
    extra=0
    fields=('matricula','modelo')


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display=('nombre','telefono','num_vehiculos','num_ordenes')
    search_fields=('nombre','telefono','vehiculo__matricula')
    inlines=[VehiculoInline]

    @admin.display(description='Vehículos')
    def num_vehiculos(self,obj): return obj.vehiculo_set.count()

    @admin.display(description='Órdenes')
    def num_ordenes(self,obj): return Orden.objects.filter(vehiculo__cliente=obj).count()


@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display=('matricula','modelo','cliente')
    list_select_related=('cliente',)
    search_fields=('matricula','modelo','cliente__nombre')
    list_filter=('modelo',)


class ConsumoInline(admin.TabularInline):
    model=Consumo
    extra=0
    can_delete=False
    readonly_fields=('pieza','cantidad')
    def has_add_permission(self,request,obj=None): return False


@admin.register(Orden)
class OrdenAdmin(admin.ModelAdmin):
    list_display=('id','vehiculo','cliente','averia','mecanico','cerrada','horas','creada')
    list_select_related=('vehiculo__cliente','mecanico')
    list_filter=('cerrada','mecanico')
    search_fields=('vehiculo__matricula','vehiculo__cliente__nombre','averia')
    fields=('vehiculo','cliente','mecanico','averia','horas','cerrada','creada')
    readonly_fields=fields
    inlines=[ConsumoInline]

    @admin.display(description='Cliente',ordering='vehiculo__cliente__nombre')
    def cliente(self,obj): return obj.vehiculo.cliente

    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False


@admin.register(Pieza)
class PiezaAdmin(admin.ModelAdmin):
    list_display=('nombre','stock','minimo')
    def save_model(self,request,obj,form,change):
        super().save_model(request,obj,form,change); transaction.on_commit(invalidate_stock)
    def has_delete_permission(self,request,obj=None): return False
