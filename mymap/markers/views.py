
from rest_framework import generics

from .serializers import MarkerSerializer


from django.views.generic import TemplateView
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from .models import Marker, ShipRoute
import json

class MarkersMapView(TemplateView):
    template_name = "map.html"

class MarkerListView(generics.ListAPIView):
    queryset = Marker.objects.all()
    serializer_class = MarkerSerializer

class ShipsRouteView(TemplateView):
    template_name = "markers/ships_route.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['ships'] = Marker.objects.all()
        return context


from geopy.distance import geodesic
from .models import Marker, ShipRoute, Port

@csrf_exempt
@require_POST
def save_ship_route(request):
    try:
        data = json.loads(request.body)
        ship_id = data.get('ship_id')
        route_steps = data.get('port_ids', [])
        name = data.get('name', 'Без названия')

        if not route_steps:
            return JsonResponse({'status': 'error', 'message': 'port_ids обязательны'}, status=400)

        coords = []
        for step in route_steps:
            if step["type"] == "port":
                port_id = step["value"]
                try:
                    port = Port.objects.get(id=port_id)
                    coords.append((port.location.y, port.location.x))
                except Port.DoesNotExist:
                    return JsonResponse({'status': 'error', 'message': f'Порт с ID {port_id} не найден'}, status=400)
            elif step["type"] == "point":
                try:
                    lon, lat = step["value"]
                    coords.append((lat, lon))
                except Exception as e:
                    return JsonResponse({'status': 'error', 'message': f'Некорректная точка: {e}'}, status=400)

        distance_km = 0.0
        for i in range(len(coords) - 1):
            distance_km += geodesic(coords[i], coords[i + 1]).kilometers

        # создаём маршрут
        route = ShipRoute.objects.create(
            name=name,
            route_ports=route_steps,
            distance_km=distance_km
        )

        if ship_id:
            ship = Marker.objects.get(id=ship_id)
            route.ships.add(ship)

        return JsonResponse({'status': 'ok', 'route_id': route.id, 'distance_km': round(distance_km, 2)})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


def ships_stats(request):
    ships = Marker.objects.all()
    result = []

    for ship in ships:
        routes = ship.routes.all()
        total_routes = routes.count()
        total_ports = sum(len(r.route_ports) for r in routes)

        result.append({
            'ship_name': ship.name,
            'total_routes': total_routes,
            'total_ports': total_ports,
        })

    return JsonResponse(result, safe=False)

@csrf_exempt
def shiproutes_api(request):
    routes = ShipRoute.objects.prefetch_related('ships').all()
    data = []
    for r in routes:
        data.append({
            'id': r.id,
            'name': r.name,
            'route_ports': r.route_ports,
            'ship_ids': [ship.id for ship in r.ships.all()],
        })
    return JsonResponse(data, safe=False)

@csrf_exempt
@require_POST
def assign_ship_to_route(request, route_id):
    try:
        data = json.loads(request.body)
        ship_id = data.get('ship_id')

        route = ShipRoute.objects.get(id=route_id)

        if ship_id:
            ship = Marker.objects.get(id=ship_id)
            route.ship = ship
            route.save()

            # 👇 синхронизируем обратную сторону
            ship.current_route = route
            ship.save()
        else:
            route.ship = None
            route.save()

        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
@require_POST
def update_ship(request, ship_id):
    try:
        data = json.loads(request.body)
        ship = Marker.objects.get(id=ship_id)

        if 'status' in data and data['status'] is not None:
            ship.status = data['status']

        if 'current_port' in data:
            port_id = data['current_port']
            ship.current_port_id = port_id if port_id else None

        ship.save()
        return JsonResponse({'status': 'ok'})
    except Marker.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Корабль не найден'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
@require_POST
def toggle_ship_on_route(request, route_id):
    try:
        data = json.loads(request.body)
        ship_id = data.get('ship_id')
        assigned = data.get('assigned', False)

        route = ShipRoute.objects.get(id=route_id)
        ship = Marker.objects.get(id=ship_id)

        if assigned:
            route.ships.add(ship)
        else:
            route.ships.remove(ship)

        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
