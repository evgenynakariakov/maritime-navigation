# navigation/mymap/markers/api.py

from rest_framework import routers
from .viewsets import MarkerViewSet, PortViewSet  # Используем относительный импорт

router = routers.DefaultRouter()
router.register(r'markers', MarkerViewSet, basename='marker')
router.register(r'ports', PortViewSet, basename='port')

urlpatterns = router.urls
