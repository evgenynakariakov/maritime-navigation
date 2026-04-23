from django.views.generic import ListView
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from django.http import JsonResponse
from .models import Cargo
from .forms import CargoForm
from markers.models import Port
from voyages.models import Voyage
from datetime import datetime
from markers.models import Marker  # ship model
from .utils import calculate_port_arrival_times


class CargoCreateView(CreateView):
    model = Cargo
    form_class = CargoForm
    template_name = 'cargo/cargo_create.html'
    success_url = reverse_lazy('cargo:cargo_list')

    def form_valid(self, form):
        response = super().form_valid(form)

        cargo = self.object
        if cargo.voyage and cargo.origin_port and cargo.destination_port:
            ports = [int(step['value']) for step in cargo.voyage.route.route_ports if step['type'] == 'port']
            port_coords = {p.id: (p.location.y, p.location.x) for p in Port.objects.filter(id__in=ports)}
            ship_speed = cargo.voyage.ship.cruising_speed or 18

            port_times = calculate_port_arrival_times(
                cargo.voyage.route.route_ports,
                ship_speed,
                cargo.voyage.start_time,
                port_coords
            )

            cargo.departure_datetime = port_times.get(cargo.origin_port.id)
            cargo.arrival_datetime = port_times.get(cargo.destination_port.id)
            cargo.save()

        return response


class CargoListView(ListView):
    model = Cargo
    template_name = 'cargo/cargo_list.html'
    context_object_name = 'cargo_list'

    def get_queryset(self):
        queryset = super().get_queryset()

        # Фильтры
        name = self.request.GET.get('search_name')
        cargo_type = self.request.GET.get('search_type')
        urgency = self.request.GET.get('search_urgency')

        if name:
            queryset = queryset.filter(name__icontains=name)
        if cargo_type and cargo_type != 'ANY':
            queryset = queryset.filter(cargo_type=cargo_type)
        if urgency and urgency != 'ANY':
            queryset = queryset.filter(urgency=urgency)

        # Сортировка
        sort_field = self.request.GET.get('sort_field')
        sort_order = self.request.GET.get('sort_order')
        allowed_fields = {
            'name': 'name',
            'weight': 'weight',
            'urgency': 'urgency',
            'created_at': 'created_at',
        }
        if sort_field in allowed_fields:
            order_by = allowed_fields[sort_field]
            if sort_order == 'desc':
                order_by = f'-{order_by}'
            queryset = queryset.order_by(order_by)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_sort_field'] = self.request.GET.get('sort_field', '')
        context['current_sort_order'] = self.request.GET.get('sort_order', '')
        context['search_name'] = self.request.GET.get('search_name', '')
        context['search_type'] = self.request.GET.get('search_type', '')
        context['search_urgency'] = self.request.GET.get('search_urgency', '')
        context['ports'] = Port.objects.all()
        return context


def available_voyages_api(request):
    origin_id = request.GET.get('origin')
    destination_id = request.GET.get('destination')
    date_str = request.GET.get('date')

    if not (origin_id and destination_id and date_str):
        return JsonResponse([], safe=False)

    try:
        date = datetime.strptime(date_str, "%Y-%m-%d").date()
        origin_id = int(origin_id)
        destination_id = int(destination_id)
    except (ValueError, TypeError):
        return JsonResponse([], safe=False)

    voyages = Voyage.objects.filter(
        start_time__date=date,
        route__route_ports__contains=[{'type': 'port', 'value': origin_id}],
    )

    matching_voyages = []

    for v in voyages:
        ports = [int(step['value']) for step in v.route.route_ports if step['type'] == 'port']
        if origin_id not in ports or destination_id not in ports:
            continue

        if ports.index(origin_id) >= ports.index(destination_id):
            continue

        # Получаем координаты всех точек (портов и вспомогательных)
        port_coords = {p.id: (p.location.y, p.location.x) for p in Port.objects.filter(id__in=ports)}
        start_time = v.start_time
        ship_speed = v.ship.cruising_speed or 18  # knots

        port_times = calculate_port_arrival_times(
            v.route.route_ports,
            ship_speed,
            start_time,
            port_coords
        )

        dep_time = port_times.get(origin_id)
        arr_time = port_times.get(destination_id)

        # 💥 проверка на None
        if not dep_time or not arr_time:
            continue

        matching_voyages.append({
            'id': v.id,
            'route_id': v.route.id,
            'ship': v.ship.name,
            'start_time': dep_time.strftime('%Y-%m-%d %H:%M'),
            'arrival_time': arr_time.strftime('%Y-%m-%d %H:%M'),
        })

    return JsonResponse(matching_voyages, safe=False)
