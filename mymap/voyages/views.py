from django.utils.dateparse import parse_datetime
from django.views.generic import TemplateView
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from .models import Voyage
from markers.models import Marker, ShipRoute
from datetime import timedelta
import json
from markers.models import Port
from cargo.utils import calculate_port_arrival_times



class VoyagePageView(TemplateView):
    template_name = "voyages/voyages.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        routes = ShipRoute.objects.all()
        voyages = Voyage.objects.select_related("ship", "route")
        ships = Marker.objects.all()

        ships_by_route = {}
        for route in routes:
            ships_by_route[route.id] = [
                (s.id, s.name, s.cruising_speed) for s in route.ships.all()
            ]

        context["routes"] = routes
        context["voyages"] = voyages
        context["ships"] = ships
        context["ships_by_route_json"] = json.dumps(ships_by_route)
        return context

@csrf_exempt
@require_POST
def create_voyage(request):
    try:
        data = json.loads(request.body)
        start_time = parse_datetime(data.get("start_time"))
        route_id = data.get("route_id")
        ship_id = data.get("ship_id")

        route = ShipRoute.objects.get(id=route_id)
        ship = Marker.objects.get(id=ship_id)

        if not route.distance_km:
            return JsonResponse({'status': 'error', 'message': 'У маршрута нет заданного расстояния'})

        if not ship.cruising_speed:
            return JsonResponse({'status': 'error', 'message': 'У корабля не задана скорость'})

        ports = [int(step['value']) for step in route.route_ports if step['type'] == 'port']
        port_coords = {p.id: (p.location.y, p.location.x) for p in Port.objects.filter(id__in=ports)}
        port_times = calculate_port_arrival_times(route.route_ports, ship.cruising_speed, start_time, port_coords)

        # находим последний порт маршрута
        last_port_id = ports[-1]
        arrival_time = port_times.get(last_port_id)

        voyage = Voyage.objects.create(
            route=route,
            ship=ship,
            start_time=start_time,
            arrival_time=arrival_time
        )

        return JsonResponse({'status': 'ok', 'voyage_id': voyage.id})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})
