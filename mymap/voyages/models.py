from django.db import models
from markers.models import Marker, ShipRoute

class Voyage(models.Model):
    route = models.ForeignKey(ShipRoute, on_delete=models.CASCADE)
    ship = models.ForeignKey(Marker, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    arrival_time = models.DateTimeField(null=True, blank=True)  # <-- новое поле

    def __str__(self):
        return f"Рейс #{self.id} ({self.route.name} - {self.ship.name})"
