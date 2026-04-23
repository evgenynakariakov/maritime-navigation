from geopy.distance import geodesic
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

def calculate_port_arrival_times(route_steps, ship_speed, start_time, port_coords):
    from geopy.distance import geodesic
    from datetime import timedelta
    import logging

    logger = logging.getLogger(__name__)
    coords = []
    port_index_map = {}

    for i, step in enumerate(route_steps):
        if step["type"] == "port":
            port_id = step["value"]
            coord = port_coords.get(port_id)
            if not coord:
                logger.warning(f"❗ Координаты не найдены для порта ID={port_id} (шаг {i})")
                continue
            coords.append(coord)
            port_index_map[len(coords) - 1] = port_id
        elif step["type"] == "point":
            lon, lat = step["value"]
            coords.append((lat, lon))
        else:
            logger.warning(f"❗ Неизвестный тип шага: {step}")

    port_times = {}
    current_time = start_time
    speed_kmph = ship_speed * 1.852

    # ⚠️ фиксируем стартовый порт
    if 0 in port_index_map:
        port_id = port_index_map[0]
        port_times[port_id] = current_time

    for i in range(len(coords) - 1):
        d_km = geodesic(coords[i], coords[i + 1]).km
        travel_time = timedelta(hours=d_km / speed_kmph)
        current_time += travel_time

        if i + 1 in port_index_map:
            port_id = port_index_map[i + 1]
            port_times[port_id] = current_time

    return port_times

