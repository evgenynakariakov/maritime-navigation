from django.contrib import admin
from django.contrib.gis import admin as geoadmin
from .models import Marker, Port, ShipRoute

@admin.register(ShipRoute)
class ShipRouteAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")  # убрали "ship"
@admin.register(Marker)
class MarkerAdmin(geoadmin.OSMGeoAdmin):
    list_display = ("name", "location")
    search_fields = ("name", "name2")




@admin.register(Port)
class PortAdmin(geoadmin.OSMGeoAdmin):
    list_display = ('name', 'location')
    search_fields = ('name',)
