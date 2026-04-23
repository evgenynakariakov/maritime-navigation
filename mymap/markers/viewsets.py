from rest_framework import viewsets
from rest_framework_gis import filters
from .models import Marker, Port
from .serializers import MarkerSerializer, PortSerializer

class MarkerViewSet(viewsets.ReadOnlyModelViewSet):
    bbox_filter_field = "location"
    filter_backends = (filters.InBBoxFilter,)
    queryset = Marker.objects.all()
    serializer_class = MarkerSerializer
class PortViewSet(viewsets.ReadOnlyModelViewSet):
    bbox_filter_field = "location"
    filter_backends = (filters.InBBoxFilter,)
    queryset = Port.objects.all()
    serializer_class = PortSerializer