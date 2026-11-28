import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import type { Feature, LineString } from 'geojson';
import type { CameraPoint } from './types.ts';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';

// Free map styles. Try the others too:
//   .../positron-gl-style/style.json  (light, minimal)
//   .../voyager-gl-style/style.json   (colourful)
const STYLE_URL = 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json';
const ROUTE_SOURCE_ID = 'route';
maplibregl.setWorkerUrl(workerUrl);

export function createMap(containerId: string, center: [number, number]): Promise<maplibregl.Map> {
    const map = new maplibregl.Map({ container: containerId, style: STYLE_URL, center, zoom: 13 });
    map.addControl(new maplibregl.NavigationControl());   // zoom and compass buttons

    return new Promise((resolve) => {
        map.on('load', () => {
            // Create the route "table" (empty for now) and the "view" that draws it in red.
            map.addSource(ROUTE_SOURCE_ID, { type: 'geojson', data: routeData([]) });
            map.addLayer({
                id: 'route-line',
                type: 'line',
                source: ROUTE_SOURCE_ID,
                paint: { 'line-color': '#ef4444', 'line-width': 4 },
            });
            resolve(map);   // the map is ready, so hand it to whoever is awaiting
        });
    });
}

export function addCameraMarkers(map: maplibregl.Map, cameras: CameraPoint[]): void {
    // ✍️ Exercise A
    for (const cam of cameras) {
        new maplibregl.Marker({ color: '#38bdf8' }).setLngLat([cam.lng, cam.lat])
            .setPopup(new maplibregl.Popup().setHTML(`<b>${cam.name}</b><br>${cam.id}`))
            .addTo(map);
    }
}

export function showRoute(map: maplibregl.Map, cameras: CameraPoint[]): void {
    const source = map.getSource<maplibregl.GeoJSONSource>(ROUTE_SOURCE_ID);
    if (source === undefined) {
        throw new Error(`Map source not found: ${ROUTE_SOURCE_ID}`);
    }
    source.setData(routeData(cameras));
}

// Converts cameras to GeoJSON, the standard JSON format for map shapes.
// A LineString is a list of [lng, lat] points connected in order.
function routeData(cameras: CameraPoint[]): Feature<LineString> {
    const points = cameras.map((c) => ([c.lng, c.lat]));
    return {
        type: 'Feature',
        properties: {},
        geometry: {
            type: 'LineString',
            coordinates: points/* ✍️ Exercise B */,
        },
    };
}

export function clearRoute(map: maplibregl.Map): void {
    // ✍️ Exercise C
    showRoute(map, [])
}
