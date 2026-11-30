"""Carga un volumen realista de datos ficticios en las cuatro bases de datos.

PostgreSQL: clientes, vehículos, piezas, órdenes y consumos (cerrando órdenes con close_order,
            así el stock se descuenta en transacción igual que desde la web).
Redis:      se invalida la caché de inventario al terminar.
MongoDB:    fichas de revisión de cada usuario y eventos de actividad repartidos en el tiempo.
Neo4j:      se reconstruye el grafo Modelo -> Avería -> Pieza a partir de los consumos.

Uso:  python manage.py poblar            (no duplica si ya se ejecutó)
      python manage.py poblar --forzar   (añade otra tanda de órdenes)
"""
import random
from datetime import timedelta, timezone as tz
from decimal import Decimal
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from django.utils import timezone
from taller.models import Cliente, Vehiculo, Pieza, Orden
from taller.services import close_order, invalidate_stock, mongo

PASSWORD = 'TallerDemo2026!'

MECANICOS = ['mecanico', 'lucia', 'javier', 'marta', 'pablo']

CLIENTES = [
    ('María López García', '612 345 781'), ('José Martín Ruiz', '623 118 904'), ('Carmen Sánchez Díaz', '634 227 015'),
    ('Antonio Fernández Gil', '645 336 126'), ('Laura Romero Navarro', '656 445 237'), ('Francisco Torres Molina', '667 554 348'),
    ('Isabel Domínguez Vega', '678 663 459'), ('Manuel Ramos Castro', '689 772 560'), ('Lucía Ortega Rubio', '690 881 671'),
    ('David Morales Iglesias', '601 990 782'), ('Paula Delgado Medina', '612 109 893'), ('Javier Castillo Garrido', '623 218 904'),
    ('Elena Herrera Cortés', '634 327 015'), ('Sergio Jiménez Lozano', '645 436 126'), ('Marta Guerrero Prieto', '656 545 237'),
    ('Alberto Muñoz Cano', '667 654 348'), ('Cristina Blanco Méndez', '678 763 459'), ('Raúl Serrano Fuentes', '689 872 560'),
    ('Beatriz Vidal Herrero', '690 981 671'), ('Pedro Marín León', '601 090 782'), ('Nuria Peña Calvo', '612 191 893'),
    ('Óscar Gallardo Santos', '623 292 904'), ('Silvia Carrasco Duran', '634 393 015'), ('Iván Pascual Vargas', '645 494 126'),
    ('Rocío Aguilar Nieto', '656 595 237'), ('Hugo Soto Bravo', '667 696 348'), ('Alicia Moreno Pardo', '678 797 459'),
    ('Fernando Rojas Esteban', '689 898 560'), ('Patricia Crespo Sáez', '690 999 671'), ('Daniel Vicente Reyes', '601 100 782'),
    ('Talleres Hermanos Ruiz S.L.', '954 223 410'), ('Autoescuela Giralda', '954 334 521'), ('Reparto Rápido Sevilla S.L.', '955 445 632'),
]

# Modelos con peso: los más habituales salen más, así el grafo tiene historial útil para recomendar.
MODELOS = [
    ('Seat Ibiza', 9), ('Renault Clio', 8), ('Volkswagen Golf', 8), ('Toyota Corolla', 7), ('Seat León', 6),
    ('Peugeot 208', 6), ('Ford Focus', 5), ('Citroën C4', 4), ('Dacia Sandero', 5), ('Kia Sportage', 4),
    ('Hyundai Tucson', 3), ('Opel Corsa', 4), ('Fiat 500', 2), ('BMW Serie 3', 2), ('Mercedes-Benz Clase A', 2),
    ('Renault Kangoo', 3), ('Nissan Qashqai', 3),
]

# nombre, stock inicial, mínimo
PIEZAS = [
    ('Aceite 5W30', 180, 20), ('Aceite 5W40', 90, 15), ('Filtro de aceite', 120, 10), ('Filtro de aire', 70, 8),
    ('Filtro de habitáculo', 45, 6), ('Filtro de combustible', 30, 5), ('Pastillas de freno delanteras', 60, 8),
    ('Pastillas de freno traseras', 40, 6), ('Discos de freno delanteros', 24, 4), ('Líquido de frenos DOT4', 50, 6),
    ('Bujía iridio', 64, 12), ('Bobina de encendido', 6, 3), ('Batería 70Ah', 9, 3), ('Batería 60Ah', 4, 3),
    ('Kit de embrague', 6, 2), ('Kit de distribución', 5, 2), ('Bomba de agua', 4, 2), ('Termostato', 8, 3),
    ('Anticongelante 5L', 40, 6), ('Escobillas limpiaparabrisas', 30, 6), ('Amortiguador delantero', 12, 4),
    ('Rótula de dirección', 10, 3), ('Neumático 205/55 R16', 32, 8), ('Correa de accesorios', 12, 3),
    ('Sensor ABS', 3, 2), ('Lámpara H7', 40, 10), ('Gas refrigerante R1234yf', 9, 3), ('Sonda lambda', 3, 2),
]

# avería -> (piezas habituales, cantidad (min, max), horas (min, max))
AVERIAS = {
    'Mantenimiento': (['Aceite 5W30', 'Filtro de aceite', 'Filtro de aire'], (1, 5), (0.8, 1.5)),
    'Revisión pre-ITV': (['Lámpara H7', 'Escobillas limpiaparabrisas', 'Líquido de frenos DOT4'], (1, 2), (0.5, 1.2)),
    'Cambio de pastillas de freno': (['Pastillas de freno delanteras', 'Pastillas de freno traseras'], (1, 1), (0.7, 1.4)),
    'Cambio de discos y pastillas': (['Discos de freno delanteros', 'Pastillas de freno delanteras'], (1, 2), (1.5, 2.5)),
    'Fallo de embrague': (['Kit de embrague'], (1, 1), (4.0, 6.5)),
    'Cambio de distribución': (['Kit de distribución', 'Bomba de agua'], (1, 1), (4.5, 7.0)),
    'Ruido en la suspensión': (['Amortiguador delantero', 'Rótula de dirección'], (1, 2), (1.5, 3.0)),
    'No arranca': (['Batería 70Ah', 'Batería 60Ah', 'Bobina de encendido'], (1, 1), (0.5, 1.5)),
    'Fallo de encendido': (['Bujía iridio', 'Bobina de encendido'], (1, 4), (1.0, 2.0)),
    'Sobrecalentamiento del motor': (['Termostato', 'Anticongelante 5L', 'Bomba de agua'], (1, 2), (1.5, 3.5)),
    'Aire acondicionado no enfría': (['Gas refrigerante R1234yf', 'Filtro de habitáculo'], (1, 1), (1.0, 2.0)),
    'Cambio de neumáticos': (['Neumático 205/55 R16'], (2, 4), (0.5, 1.0)),
    'Testigo ABS encendido': (['Sensor ABS'], (1, 1), (1.0, 2.0)),
    'Chirrido en el motor': (['Correa de accesorios'], (1, 1), (0.8, 1.5)),
    'Consumo excesivo de combustible': (['Sonda lambda', 'Filtro de combustible', 'Filtro de aire'], (1, 1), (1.0, 2.5)),
}
AVERIA_PESOS = {'Mantenimiento': 10, 'Revisión pre-ITV': 6, 'Cambio de pastillas de freno': 6, 'Cambio de neumáticos': 5}

NOTAS = {
    'Mantenimiento': ['Aceite y filtros sustituidos. Próximo cambio en 15.000 km.', 'Se recomienda revisar escobillas en la próxima visita.'],
    'Revisión pre-ITV': ['Faros regulados y lámpara de cruce cambiada. Lista para ITV.', 'Revisar holgura en rótula izquierda antes de la ITV.'],
    'Cambio de pastillas de freno': ['Discos aún dentro de tolerancia; vigilar en 10.000 km.', 'Pastillas montadas y sensor de desgaste comprobado.'],
    'Cambio de discos y pastillas': ['Discos rayados sustituidos. Prueba de frenada correcta.'],
    'Fallo de embrague': ['Volante bimasa con desgaste leve; avisar al cliente.', 'Embrague cambiado, punto de mordida ajustado.'],
    'Cambio de distribución': ['Distribución y bomba de agua sustituidas. Pegatina de kilometraje puesta.'],
    'Ruido en la suspensión': ['Amortiguador delantero derecho perdía aceite.', 'Ruido persiste en baches; revisar silentblocks.'],
    'No arranca': ['Batería sin carga; alternador comprobado y correcto.', 'Fallo intermitente: dejar en observación.'],
    'Fallo de encendido': ['Cilindro 3 con bobina defectuosa.', 'Bujías cambiadas, ralentí estable.'],
    'Sobrecalentamiento del motor': ['Termostato bloqueado cerrado. Circuito purgado.', 'Revisar posible fuga en manguito inferior.'],
    'Aire acondicionado no enfría': ['Recarga de gas y prueba de fugas sin incidencias.'],
    'Cambio de neumáticos': ['Alineación recomendada; desgaste irregular en el delantero izquierdo.'],
    'Testigo ABS encendido': ['Sensor trasero izquierdo sustituido, testigo apagado.'],
    'Chirrido en el motor': ['Correa agrietada sustituida; tensor en buen estado.'],
    'Consumo excesivo de combustible': ['Sonda lambda con lectura lenta. Pendiente de confirmar tras prueba.'],
}

LETRAS = 'BCDFGHJKLMNPRSTVWXYZ'


def matricula(rng):
    return f'{rng.randint(0, 9999):04d}{"".join(rng.choice(LETRAS) for _ in range(3))}'


def elegir(rng, pares):
    return rng.choices([p for p, _ in pares], weights=[w for _, w in pares])[0]


class Command(BaseCommand):
    help = 'Carga un volumen realista de datos ficticios (clientes, vehículos, piezas, órdenes, fichas y actividad)'

    def add_arguments(self, parser):
        parser.add_argument('--ordenes', type=int, default=120, help='Número de órdenes a crear (por defecto 120)')
        parser.add_argument('--forzar', action='store_true', help='Añade otra tanda aunque ya haya datos')
        parser.add_argument('--semilla', type=int, default=2026)

    def handle(self, *args, ordenes, forzar, semilla, **kwargs):
        rng = random.Random(semilla)
        if Orden.objects.count() >= 40 and not forzar:
            self.stdout.write(self.style.WARNING('Ya hay datos cargados. Usa --forzar para añadir otra tanda.'))
            return

        call_command('demo')  # usuarios, grupos y datos mínimos de partida

        # --- Usuarios: más mecánicos para repartir el trabajo ---
        g_mec = Group.objects.get(name='Mecanico')
        mecanicos = []
        for nombre in MECANICOS:
            u, creado = User.objects.get_or_create(username=nombre)
            if creado:
                u.set_password(PASSWORD); u.save()
            u.groups.add(g_mec)
            mecanicos.append(u)
        admin = User.objects.get(username='admin')
        recepcion = User.objects.get(username='recepcion')

        # --- PostgreSQL: clientes, vehículos y piezas ---
        clientes = [Cliente.objects.get_or_create(nombre=n, defaults={'telefono': t})[0] for n, t in CLIENTES]
        vehiculos = list(Vehiculo.objects.all())
        while len(vehiculos) < 60:
            m = matricula(rng)
            if Vehiculo.objects.filter(matricula=m).exists():
                continue
            vehiculos.append(Vehiculo.objects.create(cliente=rng.choice(clientes), matricula=m, modelo=elegir(rng, MODELOS)))
        piezas = {}
        for nombre, stock, minimo in PIEZAS:
            p, creada = Pieza.objects.get_or_create(nombre=nombre, defaults={'stock': stock, 'minimo': minimo})
            if not creada and p.stock < stock:
                p.stock = stock; p.minimo = minimo; p.save(update_fields=['stock', 'minimo'])
            piezas[nombre] = p

        # Algunos clientes vuelven: el historial del vehículo tiene varias órdenes.
        habituales = rng.sample(vehiculos, 15)
        averias = list(AVERIAS)
        pesos_averia = [AVERIA_PESOS.get(a, 3) for a in averias]
        ahora = timezone.now()
        creadas, cerradas, fallidas = [], 0, 0

        for i in range(ordenes):
            v = rng.choice(habituales) if rng.random() < 0.35 else rng.choice(vehiculos)
            averia = rng.choices(averias, weights=pesos_averia)[0]
            mec = rng.choices(mecanicos, weights=[5, 4, 4, 3, 2])[0]
            dias = rng.uniform(0, 150) if i < ordenes * 0.8 else rng.uniform(0, 6)
            o = Orden.objects.create(vehiculo=v, mecanico=mec, averia=averia)
            fecha = ahora - timedelta(days=dias, hours=rng.uniform(0, 9))
            Orden.objects.filter(pk=o.pk).update(creada=fecha)
            creadas.append((o, fecha))

            # Las antiguas casi siempre cerradas; las de esta semana suelen seguir abiertas.
            if rng.random() < (0.9 if dias > 6 else 0.25):
                lista, (qmin, qmax), (hmin, hmax) = AVERIAS[averia]
                pieza = piezas[lista[0] if rng.random() < 0.65 else rng.choice(lista)]
                cantidad = rng.randint(qmin, qmax)
                horas = Decimal(str(round(rng.uniform(hmin, hmax) * 4) / 4))
                try:
                    close_order(o.pk, pieza.pk, cantidad, horas, mec)
                    cerradas += 1
                except ValueError:
                    fallidas += 1  # sin stock: la orden queda abierta, como pasaría en el taller

        # --- MongoDB: fichas de revisión de cada usuario ---
        autores = mecanicos + [admin, recepcion]
        fichas = []
        for o, fecha in rng.sample(creadas, min(45, len(creadas))):
            autor = o.mecanico if rng.random() < 0.7 else rng.choice(autores)
            nota = rng.choice(NOTAS.get(o.averia, ['Revisión realizada sin incidencias.']))
            o.refresh_from_db(fields=['cerrada'])
            fichas.append({'orden_id': o.pk, 'autor_id': autor.pk, 'nota': nota,
                           'estado': 'revisado' if o.cerrada and rng.random() < 0.7 else 'pendiente'})
        if fichas:
            mongo.revisiones.insert_many(fichas)

        # --- MongoDB: actividad repartida en el tiempo (además de la que genera close_order) ---
        eventos = []
        todos = autores
        for o, fecha in creadas:
            eventos.append({'usuario_id': recepcion.pk, 'usuario': recepcion.username, 'accion': 'crear_orden',
                            'fecha': fecha.astimezone(tz.utc), 'detalle': {'orden_id': o.pk}})
        for _ in range(ordenes * 4):
            u = rng.choice(todos)
            accion = rng.choices(['consultar_stock', 'consultar_orden', 'login'], weights=[5, 4, 2])[0]
            cuando = ahora - timedelta(days=rng.uniform(0, 150), hours=rng.uniform(0, 10))
            detalle = {'orden_id': rng.choice(creadas)[0].pk} if accion == 'consultar_orden' else (
                {'cache_hit': rng.random() < 0.8} if accion == 'consultar_stock' else {})
            eventos.append({'usuario_id': u.pk, 'usuario': u.username, 'accion': accion,
                            'fecha': cuando.astimezone(tz.utc), 'detalle': detalle})
        mongo.actividad.insert_many(eventos)

        # --- Redis y Neo4j ---
        invalidate_stock()
        call_command('reconstruir_grafo')

        abiertas = Orden.objects.filter(cerrada=False).count()
        bajas = sum(p.stock <= p.minimo for p in Pieza.objects.all())
        self.stdout.write(self.style.SUCCESS(
            f'Listo: {len(clientes)} clientes, {Vehiculo.objects.count()} vehículos, {Pieza.objects.count()} piezas '
            f'({bajas} con stock bajo), {Orden.objects.count()} órdenes ({abiertas} abiertas, {cerradas} cerradas ahora'
            f'{f", {fallidas} sin stock" if fallidas else ""}), {len(fichas)} fichas y {len(eventos)} eventos.'))
