
from rest_framework.routers import DefaultRouter
from markers.viewsets import MarkerViewSet, PortViewSet
router = DefaultRouter()
router.register(r'markers', MarkerViewSet, basename='marker')

from markers.views import ShipsRouteView, save_ship_route

from django.urls import path, include
from django.contrib import admin
from markers.views import MarkersMapView
from markers.views import ships_stats
router.register(r'ports', PortViewSet, basename='port')

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "api/", include("markers.api")
    ),
    path(
        "markers/",
        include("markers.urls"),
    ),
    #path('', include(router.urls)),

    path(
        "map/", MarkersMapView.as_view()
    ),
path('', include('core.urls', namespace='core')),
path('cargo/', include('cargo.urls', namespace='cargo')),
    path('ships/stats/', ships_stats, name='ships_stats'),
    path('ships/save_route/', save_ship_route, name='save_ship_route'),
    path('voyages/', include('voyages.urls', namespace='voyages')),


]
