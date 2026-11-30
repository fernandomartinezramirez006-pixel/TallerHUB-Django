from django import forms
from django.contrib.auth import get_user_model
from .models import Orden,Pieza
class OrdenForm(forms.ModelForm):
    class Meta:
        model=Orden
        fields=['vehiculo','mecanico','averia']
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['mecanico'].queryset=get_user_model().objects.filter(groups__name='Mecanico')
        self.fields['vehiculo'].queryset=self.fields['vehiculo'].queryset.select_related('cliente')
        self.fields['vehiculo'].label_from_instance=lambda v: f'{v} — {v.cliente.nombre}'
class CierreForm(forms.Form):
    pieza=forms.ModelChoiceField(queryset=Pieza.objects.all())
    cantidad=forms.IntegerField(min_value=1)
    horas=forms.DecimalField(min_value=0,max_digits=5,decimal_places=2)
class RevisionForm(forms.Form):
    orden=forms.ModelChoiceField(queryset=Orden.objects.all())
    nota=forms.CharField(max_length=500,widget=forms.Textarea)
    estado=forms.ChoiceField(choices=[('pendiente','Pendiente'),('revisado','Revisado')])
