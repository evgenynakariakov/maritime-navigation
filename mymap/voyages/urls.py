from django.urls import path
from .views import VoyagePageView, create_voyage

app_name = 'voyages'

urlpatterns = [
    path('', VoyagePageView.as_view(), name='voyage_page'),
    path('create/', create_voyage, name='create_voyage'),  # 👈 ВАЖНО
]