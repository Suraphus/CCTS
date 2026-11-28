import './style.css';
import { getEl } from './dom.ts';
import { CAMERAS } from './cameras.ts';
import { createMap, addCameraMarkers, showRoute, clearRoute } from './map.ts';

const map = await createMap('map', [100.5018, 13.7563]);
addCameraMarkers(map, CAMERAS);

const btnRoute = getEl<HTMLButtonElement>('#btn-route');
const btnClear = getEl<HTMLButtonElement>('#btn-clear');

// TODO 1: when btnRoute is clicked → routeLine = drawRoute(map, CAMERAS)
btnRoute.addEventListener('click', () => {
  showRoute(map, CAMERAS);
});

// TODO 2: when btnClear is clicked → if routeLine isn't null, call routeLine.remove(), then set it back to null
btnClear.addEventListener('click', () => {
  clearRoute(map);
})