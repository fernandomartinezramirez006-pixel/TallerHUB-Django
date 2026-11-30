from django.core.management.base import BaseCommand
from taller.models import Consumo
from taller.services import project_consumo,graph_query
class Command(BaseCommand):
    help='Reconstruye las relaciones de TallerHub desde SQL (solo entorno dedicado)'
    def handle(self,*args,**kwargs):
        graph_query('MATCH (n) WHERE n:Modelo OR n:Averia OR n:Pieza DETACH DELETE n')
        for pk in Consumo.objects.values_list('pk',flat=True): project_consumo(pk)
        self.stdout.write(self.style.SUCCESS('Grafo reconstruido'))
