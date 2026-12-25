Personal location history, like Google Timeline but on your own server. Feed it from OwnTracks, GPSLogger, Home Assistant or a Google Takeout export, and it works out your visits and trips and draws them on a map.

Open `http://<your-host>:8130` and set the admin password straight away, since until then whoever gets there first can. Then feed it locations: Settings --> Integrations has ready-made setups for OwnTracks, GPSLogger and Overland using the API token it makes for you, and Settings --> Import Data takes GPX, GeoJSON and Google Takeout files.

Place names come from Paikka (geo.dedicatedcode.com, run by Reitti's makers) and OpenStreetMap's Nominatim, which both get the coordinates of the places you stop at. Switch them off, or add your own Photon or Nominatim, under Settings --> Geocoding. The map pages also load tiles and scripts straight from OpenStreetMap, unpkg.com and openmaptiles.github.io, and Reitti checks static.reitti.dev for updates.

The PostGIS image is x86 only, so this won't run on a Raspberry Pi or other ARM box. Your location history lives in the `postgis-data` folder and Reitti's own files in `reitti-data`.

Docs: https://www.dedicatedcode.com/projects/reitti/
