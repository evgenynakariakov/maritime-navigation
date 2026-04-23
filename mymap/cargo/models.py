from django.db import models
from markers.models import  Port
from voyages.models import Voyage  # Импорт рейсов
from datetime import timedelta

class Cargo(models.Model):
    class CargoType(models.TextChoices):
        CONTAINER = 'CONTAINER', 'Контейнер'
        LIQUID = 'LIQUID', 'Наливной'
        BULK = 'BULK', 'Насыпной'
        VEHICLE = 'VEHICLE', 'Транспорт'
        OTHER = 'OTHER', 'Прочее'

    class UrgencyType(models.TextChoices):
        STANDARD = 'STANDARD', 'Стандартная'
        EXPRESS = 'EXPRESS', 'Экспресс'
        CRITICAL = 'CRITICAL', 'Критическая'

    name = models.CharField(max_length=100, verbose_name="Название груза")
    cargo_type = models.CharField(max_length=20, choices=CargoType.choices, default=CargoType.CONTAINER, verbose_name="Тип груза")
    weight = models.FloatField(verbose_name="Вес (тонны)")
    length = models.FloatField(verbose_name="Длина (м)")
    width = models.FloatField(verbose_name="Ширина (м)")
    height = models.FloatField(verbose_name="Высота (м)")
    urgency = models.CharField(max_length=20, choices=UrgencyType.choices, default=UrgencyType.STANDARD, verbose_name="Срочность")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создано")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлено")
    origin_port = models.ForeignKey(Port, on_delete=models.SET_NULL, null=True, related_name='origin_cargo')
    destination_port = models.ForeignKey(Port, on_delete=models.SET_NULL, null=True, related_name='destination_cargo')
    departure_date = models.DateField(null=True, blank=True)

    departure_datetime = models.DateTimeField(null=True, blank=True, verbose_name="Время отправления")
    arrival_datetime = models.DateTimeField(null=True, blank=True, verbose_name="Время прибытия")

    voyage = models.ForeignKey(
        Voyage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cargos',
        verbose_name='Рейс'
    )

    def __str__(self):
        return self.name

    @property
    def duration_text(self):
        if self.departure_datetime and self.arrival_datetime:
            delta = self.arrival_datetime - self.departure_datetime
            total_minutes = int(delta.total_seconds() // 60)
            hours, minutes = divmod(total_minutes, 60)
            if hours and minutes:
                return f"{hours} ч {minutes} мин"
            elif hours:
                return f"{hours} ч"
            elif minutes:
                return f"{minutes} мин"
        return "—"