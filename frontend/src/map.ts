import * as L from 'leaflet';                 // like Python's `import leaflet as L`
import 'leaflet/dist/leaflet.css';            // a "side-effect" import: Vite adds this CSS to the page
import iconUrl from 'leaflet/dist/images/marker-icon.png';
import iconRetinaUrl from 'leaflet/dist/images/marker-icon-2x.png';
import shadowUrl from 'leaflet/dist/images/marker-shadow.png';
import type { CameraPoint } from './types.ts';

// Bundlers like Vite rename image files, which breaks how Leaflet finds its default
// marker images. So we import the images ourselves (Vite gives us their URLs as strings)
// and build the icon explicitly.
const cameraIcon = L.icon({
    iconUrl,                 // shorthand for `iconUrl: iconUrl`
    iconRetinaUrl,
    shadowUrl,
    iconSize: [25, 41],
    iconAnchor: [12, 41],    // the pixel of the image that sits on the coordinate (the pin's tip)
    popupAnchor: [1, -34],
    shadowSize: [41, 41],
});

export function createMap(containerId: string, center: L.LatLngExpression): L.Map {
    const map = L.map(containerId).setView(center, 14);   // 14 = zoom level
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap contributors',    // required by OpenStreetMap's usage terms
    }).addTo(map);
    return map;
}

export function addCameraMarkers(map: L.Map, cameras: CameraPoint[]): void {
    for (const cam of cameras) {
        L.marker([cam.lat, cam.lng], { icon: cameraIcon })
            .bindPopup(`<b>${cam.name}</b><br>${cam.id}`)
            .addTo(map);
    }
}

export function drawRoute(map: L.Map, cameras: CameraPoint[]): L.Polyline {
    // turn the cameras into a list of coordinates, draw a red line through them, return the line
    const points = cameras.map((c) => L.latLng(c.lat, c.lng));
    return L.polyline(points, { color: 'red', weight: 4 }).addTo(map);
}
