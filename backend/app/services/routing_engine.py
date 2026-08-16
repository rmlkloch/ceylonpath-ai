import math
import httpx

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance in kilometers between two points 
    on the earth (specified in decimal degrees)
    """
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

class PairwiseRouter:
    """
    Service class for calculating complex spatial routing.
    Now uses OSRM for multi-route alternatives and 15km buffer filtering for hidden gems.
    """

    def __init__(self):
        self.osrm_base_url = "http://router.project-osrm.org/route/v1/driving/"

    def calculate_multi_route(self, waypoints: list, available_gems: list) -> dict:
        if not waypoints or len(waypoints) < 2:
            return {"status": "error", "routes": [], "message": "At least 2 waypoints required."}
            
        coords_str = ";".join([f"{wp['longitude']},{wp['latitude']}" for wp in waypoints])
        url = f"{self.osrm_base_url}{coords_str}?overview=full&alternatives=true&geometries=geojson"
        
        try:
            response = httpx.get(url, timeout=15.0)
            response.raise_for_status()
            data = response.json()
        except Exception:
            return {"status": "error", "routes": []}
            
        if data.get("code") != "Ok":
            return {"status": "error", "routes": []}
            
        routes = []
        for i, route_data in enumerate(data.get("routes", [])):
            distance_km = float(round(route_data.get("distance", 0) / 1000.0, 2))
            duration_mins = int(route_data.get("duration", 0) / 60.0)
            
            # The coordinates are returned as [lon, lat] from OSRM GeoJSON
            geometry = route_data.get("geometry", {})
            coords = geometry.get("coordinates", [])
            
            # Filter gems within 15km of this specific route
            corridor_gems = self._filter_gems_along_route(coords, available_gems, buffer_km=15.0)
            
            routes.append({
                "route_id": i + 1,
                "distance_km": distance_km,
                "duration_mins": duration_mins,
                "corridor_gems": corridor_gems,
                "geometry": geometry
            })
            
        return {
            "status": "success",
            "routes": routes
        }

    def _filter_gems_along_route(self, route_coords, available_gems, buffer_km):
        if not available_gems or not route_coords:
            return []
            
        filtered_gems = []
        for gem in available_gems:
            gem_lat = gem.get('latitude')
            gem_lon = gem.get('longitude')
            if gem_lat is None or gem_lon is None:
                continue
                
            is_close = False
            # Step by 10 points to optimize distance calculation for long routes
            step = max(1, len(route_coords) // 100)
            for i in range(0, len(route_coords), step):
                r_lon, r_lat = route_coords[i]
                if haversine_distance(gem_lat, gem_lon, r_lat, r_lon) <= buffer_km:
                    is_close = True
                    break
                    
            if is_close:
                filtered_gems.append(gem)
                
        return filtered_gems
