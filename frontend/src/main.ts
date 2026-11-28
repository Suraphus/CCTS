import './style.css';
import type { Polyline } from 'leaflet';
import { getEl } from './dom.ts';
import { CAMERAS } from './cameras.ts';
import { createMap, addCameraMarkers, drawRoute } from './map.ts';

const map = createMap('map', [13.7563, 100.5018]);
addCameraMarkers(map, CAMERAS);

const btnRoute = getEl<HTMLButtonElement>('#btn-route');
const btnClear = getEl<HTMLButtonElement>('#btn-clear');

let routeLine: Polyline | null = null;   // Python: route_line: Polyline | None = None

// TODO 1: when btnRoute is clicked → routeLine = drawRoute(map, CAMERAS)
btnRoute.addEventListener('click', () => {
  if (routeLine) return;
  routeLine = drawRoute(map, CAMERAS);
  map.fitBounds(routeLine.getBounds());
});

// TODO 2: when btnClear is clicked → if routeLine isn't null, call routeLine.remove(), then set it back to null
btnClear.addEventListener('click', () => {
  if (routeLine === null) return;
  routeLine.remove();
  routeLine = null;
})