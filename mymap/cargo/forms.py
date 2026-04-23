# cargo/forms.py

from django import forms
from .models import Cargo

class CargoForm(forms.ModelForm):
    class Meta:
        model = Cargo
        fields = [
            'name',
            'cargo_type',
            'weight',
            'length',
            'width',
            'height',
            'urgency',
            'description',
            'origin_port', 'destination_port',
            'departure_date', 'voyage'
        ]
        # Можно указывать виджеты для кастомизации
        widgets = {
            'cargo_type': forms.Select(attrs={'class': 'form-control'}),
            'urgency': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'departure_date': forms.DateInput(attrs={'type': 'date'}),
            'voyage': forms.Select(),
        }
        # Или добавить классы/плейсхолдеры для остальных полей
