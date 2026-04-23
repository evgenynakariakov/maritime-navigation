# markers/models.py

from django.contrib.gis.db import models
from django.contrib.gis.db import models as gis_models

class Marker(models.Model):
    name = models.CharField(max_length=200)
    location = models.PointField()

    cruising_speed = models.FloatField(default=0.0)
    max_weight = models.FloatField(default=0.0)

    current_port = models.ForeignKey(
        'Port', null=True, blank=True, on_delete=models.SET_NULL
    )

    # 👉 Добавляем ID текущего маршрута
    current_route = models.ForeignKey(
        'ShipRoute', null=True, blank=True, on_delete=models.SET_NULL, related_name='current_ships'
    )

    STATUS_CHOICES = [
        ('idle', 'Ожидает'),
        ('loading', 'Погрузка'),
        ('unloading', 'Разгрузка'),
        ('en_route', 'В пути'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='idle')

    def __str__(self):
        return self.name


class Port(models.Model):
    name = models.CharField(max_length=255)
    location = models.PointField()

    class Meta:
        db_table = 'ports'
        verbose_name = "Порт"
        verbose_name_plural = "Порты"

    def __str__(self):
        return self.name


class ShipRoute(models.Model):
    name = models.CharField(max_length=255)
    route_ports = models.JSONField()
    ships = models.ManyToManyField('Marker', blank=True, related_name='assigned_routes')
    distance_km = models.FloatField(default=0.0)  # ← новое поле
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


