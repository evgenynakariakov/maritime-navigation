from django.urls import path
from .views import HomePageView, HelpPageView

app_name = 'core'

urlpatterns = [
    path('', HomePageView.as_view(), name='home'),
    path('help/', HelpPageView.as_view(), name='help'),
]
