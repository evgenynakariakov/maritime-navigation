// navigation/mymap/markers/static/map.js

const copy = "&copy; <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a>";
const url = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png";
const layer = L.tileLayer(url, {
  attribution: copy,
});
const map = L.map("map", {
  layers: [layer],
  minZoom: 5,
});
map
  .locate()
  .on("locationfound", (e) => map.setView(e.latlng, 8))
  .on("locationerror", () => map.setView([0, 0], 5));

// Определение кастомной иконки для маркеров
const markerIcon = L.icon({
    iconUrl: '/static/icons/marker-icon.png', // Путь к вашей иконке маркера
    iconSize: [25, 41], // Размер иконки
    iconAnchor: [12, 41], // Точка якоря иконки
    popupAnchor: [1, -34], // Точка якоря попапа относительно иконки
    shadowUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png', // Тень иконки
    shadowSize: [41, 41]
});

// Определение кастомной иконки для портов
const portIcon = L.icon({
    iconUrl: '/static/icons/port-icon.png', // Путь к вашей иконке порта
    iconSize: [30, 45], // Размер иконки (можно изменить по необходимости)
    iconAnchor: [15, 45], // Точка якоря иконки
    popupAnchor: [1, -34], // Точка якоря попапа относительно иконки
    shadowUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png', // Тень иконки
    shadowSize: [41, 41]
});

const layers = {};
const controlLayers = L.control.layers(null, layers).addTo(map);
const rasterLayers = {}; // Объект для растровых слоёв

// Создаём отдельный слой для портов
const portLayer = L.layerGroup().addTo(map);
controlLayers.addOverlay(portLayer, 'Порты');

// Функция для обновления блока info
function updateInfo(content) {
    document.getElementById('info').innerHTML = content;
}

async function getNearestMarkerDistance(lat, lng) {
    const response = await fetch(`/nearest_marker_distance/?lat=${lat}&lng=${lng}`);
    if (!response.ok) {
        console.error('Ошибка при получении расстояния:', response.statusText);
        return {};
    }
    const data = await response.json();
    return data;
}

async function load_all_markers() {
    const markers_url = "/api/markers/?t=" + new Date().getTime(); // Добавляем временную метку
    const response = await fetch(markers_url, { cache: 'no-store' });
    if (!response.ok) {
        console.error('Ошибка при загрузке маркеров:', response.statusText);
        return;
    }
    const geojson = await response.json();
    console.log('Загруженные маркеры:', geojson);
    return geojson;
}

async function load_all_ports() {
    const ports_url = "/api/ports/?t=" + new Date().getTime(); // Добавляем временную метку
    const response = await fetch(ports_url, { cache: 'no-store' });
    if (!response.ok) {
        console.error('Ошибка при загрузке портов:', response.statusText);
        return;
    }
    const geojson = await response.json();
    console.log('Загруженные порты:', geojson);
    return geojson;
}

async function render_markers() {
    try {
        const markers = await load_all_markers();
        const ports = await load_all_ports();

        const newLayers = {};

        // Отображение маркеров с кастомной иконкой
        L.geoJSON(markers, {
            pointToLayer: (feature, latlng) => {
                return L.marker(latlng, { icon: markerIcon });
            },
            onEachFeature: (feature, layer) => {
                const groupName = feature.properties.name2;
                if (!newLayers[groupName]) {
                    newLayers[groupName] = L.layerGroup();
                }
                newLayers[groupName].addLayer(layer);

                // Обработчик клика для маркеров
                layer.on('click', async (e) => {
                    const coords = e.latlng;
                    const infoContent = `<ul>
                        <li><strong>Название</strong>: ${feature.properties.name}</li>
                        <li><strong>Тип</strong>: ${feature.properties.name2}</li>
                        <li><strong>Координаты</strong>: ${coords.lat}, ${coords.lng}</li>
                    </ul>`;
                    updateInfo(infoContent);

                    const distanceData = await getNearestMarkerDistance(coords.lat, coords.lng);
                    if (distanceData.distance !== null) {
                        const distanceInfo = `До ближайшего объекта Порт "${distanceData.name}" - ${distanceData.distance.toFixed(2)} метров`;
                        updateInfo(`${infoContent}<p>${distanceInfo}</p>`);
                    } else {
                        updateInfo(`${infoContent}<p>Нет близлежащих объектов.</p>`);
                    }
                });
            }
        }).addTo(map);

        // Очистка слоя портов перед добавлением новых
        portLayer.clearLayers();

        // Отображение портов с кастомной иконкой
        if (ports && ports.features.length > 0) {
            L.geoJSON(ports, {
                pointToLayer: (feature, latlng) => {
                    return L.marker(latlng, { icon: portIcon });
                },
                onEachFeature: (feature, layer) => {
                    // Обработчик клика для портов
                    layer.on('click', (e) => {
                        const coords = e.latlng;
                        const infoContent = `<ul>
                            <li><strong>Название порта</strong>: ${feature.properties.name}</li>
                            <li><strong>Координаты</strong>: ${coords.lat}, ${coords.lng}</li>
                        </ul>`;
                        updateInfo(infoContent);
                    });

                    // Также можно оставить popup, если нужно
                    layer.bindPopup(`<strong>${feature.properties.name}</strong><br>Порт`);
                }
            }).addTo(portLayer);
        } else {
            console.warn('Нет данных для портов.');
        }

        // Обновление слоёв
        for (const groupName in layers) {
            if (layers.hasOwnProperty(groupName)) {
                map.removeLayer(layers[groupName]);
                controlLayers.removeLayer(layers[groupName]);
            }
        }

        for (const groupName in newLayers) {
            if (newLayers.hasOwnProperty(groupName)) {
                layers[groupName] = newLayers[groupName];
                controlLayers.addOverlay(newLayers[groupName], groupName);
                newLayers[groupName].addTo(map);
            }
        }

        // Добавление тестового маркера (можно удалить после проверки)
        L.marker([51.5074, -0.1278], { icon: markerIcon }).addTo(map).bindPopup('Тестовый маркер');
    } catch (error) {
        console.error('Ошибка при отрисовке маркеров и портов:', error);
    }
}

async function loadPolygons() {
    const polygons_url = '/geojson/polygons/?t=' + new Date().getTime(); // Добавляем временную метку
    const response = await fetch(polygons_url, { cache: 'no-store' });
    if (!response.ok) {
        console.error('Ошибка при загрузке полигонов:', response.statusText);
        return;
    }
    const geojson = await response.json();
    return geojson;
}

async function renderPolygons() {
    const polygons = await loadPolygons();
    if (polygons && polygons.features.length > 0) {
        L.geoJSON(polygons, {
            style: {
                color: 'blue',
                weight: 2,
            },
            onEachFeature: (feature, layer) => {
                layer.bindPopup(`<strong>${feature.properties.name}</strong>`);
            }
        }).addTo(map);
    } else {
        console.warn('Нет данных для полигонов.');
    }
}

// Вызываем функции для отрисовки полигонов и маркеров
renderPolygons();
render_markers();

const rasterLayer1 = L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://opentopomap.org">OpenTopoMap</a>'
});

rasterLayers['OpenTopoMap'] = rasterLayer1;

controlLayers.addOverlay(rasterLayer1, 'OpenTopoMap');

// Перерисовка маркеров при изменении масштаба карты
map.on('moveend', render_markers);
