
from .views import MarkerListView
from .views import ships_stats


from markers.views import MarkersMapView

from django.urls import path

from .views import ShipsRouteView, save_ship_route, assign_ship_to_route,shiproutes_api, update_ship,toggle_ship_on_route

app_name = "markers"

urlpatterns = [
    path(
        "map/", MarkersMapView.as_view()
    ),
    path('geojson/', MarkerListView.as_view(), name='geojson'),

    path('ships/', ShipsRouteView.as_view(), name='ships_route'),
    path('ships/save_route/', save_ship_route, name='save_ship_route'),
    path('ships/stats/', ships_stats, name='ships_stats'),
    path('api/shiproutes/', shiproutes_api, name='shiproutes_api'),
    path('api/shiproutes/<int:route_id>/assign_ship/', assign_ship_to_route, name='assign_ship_to_route'),
    path('api/update_ship/<int:ship_id>/', update_ship, name='update_ship'),
    path('api/shiproutes/<int:route_id>/toggle_ship/', toggle_ship_on_route, name='toggle_ship_on_route'),
]