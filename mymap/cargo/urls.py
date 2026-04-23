# cargo/urls.py
from django.urls import path
from .views import CargoCreateView, CargoListView
from .views import available_voyages_api
app_name = 'cargo'

urlpatterns = [
    path('create/', CargoCreateView.as_view(), name='cargo_create'),
    path('list/', CargoListView.as_view(), name='cargo_list'),
    path('api/available_voyages/', available_voyages_api, name='available_voyages_api'),
]
