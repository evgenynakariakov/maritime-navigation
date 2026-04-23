from rest_framework import serializers  # ← добавь эту строку
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from .models import Marker, Port

class MarkerSerializer(GeoFeatureModelSerializer):
    current_port = serializers.PrimaryKeyRelatedField(queryset=Port.objects.all(), allow_null=True)

    class Meta:
        model = Marker
        geo_field = "location"
        fields = ("id", "name", "max_weight", "cruising_speed", "status", "current_port")



class PortSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = Port
        fields = ('id', 'name')
        geo_field = 'location'