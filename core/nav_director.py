import os
import math
import re
from config import DATA_DIR
from core.GoogleRouteEngine import GoogleRouteEngine

class NavDirector:
    def __init__(self, destination="downtown"):
        """
        Initialize the navigation director utilizing the Google Maps routing engine.
        Tracks active route steps, current step index, and heading completion hysteresis.
        """
        self.destination = destination.lower()
        self.telemetry_file = os.path.join(DATA_DIR, 'telemetry.csv')
        
        print(f"🗺️ Initializing Google Route Engine for destination: {self.destination}")
        self.route_engine = GoogleRouteEngine(telemetry_csv=self.telemetry_file)
        
        self.current_step_idx = 0
        self._init_route_steps()

    def _init_route_steps(self):
        """Pre-processes Google route engine steps into structured navigation steps with target headings."""
        raw_steps = self.route_engine.get_maneuver_steps()
        self.route_steps = []
        
        if not raw_steps:
            return

        for idx, step in enumerate(raw_steps):
            clean_inst = re.sub('<[^<]+?>', '', step.get("instruction", ""))
            maneuver = step.get("maneuver", "straight").lower()
            
            nav_type = "straight"
            if "left" in maneuver:
                nav_type = "turn-left"
            elif "right" in maneuver:
                nav_type = "turn-right"
            elif "u-turn" in maneuver or "uturn" in maneuver:
                nav_type = "u_turn"

            start_lat, start_lon = step["start_location"]
            end_lat, end_lon = step["end_location"]
            
            # Compute target exit heading
            target_heading = self._calculate_bearing(start_lat, start_lon, end_lat, end_lon)

            self.route_steps.append({
                'lat': start_lat,
                'lon': start_lon,
                'end_lat': end_lat,
                'end_lon': end_lon,
                'type': nav_type,
                'instruction': clean_inst,
                'alert': f"In {int(step.get('distance', 0))}m: {clean_inst}" if clean_inst else "",
                'target_heading': target_heading
            })

    def _calculate_bearing(self, lat1, lon1, lat2, lon2):
        """Calculates initial bearing from point 1 to point 2 in degrees (0 - 360)."""
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dlambda = math.radians(lon2 - lon1)
        y = math.sin(dlambda) * math.cos(phi2)
        x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dlambda)
        bearing = math.degrees(math.atan2(y, x))
        return (bearing + 360) % 360

    def _haversine(self, lat1, lon1, lat2, lon2):
        """Great-circle distance between two points in meters."""
        R = 6371000.0
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        a = math.sin(dphi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0)**2
        return R * 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    def get_current_nav_state(self, curr_lat, curr_lon, curr_heading=None):
        """
        Returns (nav_type, alert_text, maneuver_text, dist_to_step)
        Advances to the subsequent maneuver step as soon as:
        1. Distance to maneuver vertex <= 6.0 meters
        2. OR Vehicle heading aligns within 25 degrees of the step's exit heading.
        """
        if curr_lat is None or curr_lon is None:
            return "straight", "", "", 999.0

        if not hasattr(self, 'route_steps') or not self.route_steps:
            # Fallback to route engine direct query
            inst, dist, diff = self.route_engine.find_upcoming_maneuver(curr_lat, curr_lon)
            nav_type = "straight"
            if diff < -45.0:
                nav_type = "turn-left"
            elif diff > 45.0:
                nav_type = "turn-right"
            alert = f"In {int(dist)}m: {inst}" if inst else ""
            return nav_type, alert, inst, dist

        current_step = self.route_steps[self.current_step_idx]
        dist_to_step = self._haversine(curr_lat, curr_lon, current_step['lat'], current_step['lon'])

        # TRANSITION CHECK:
        # 1. Distance threshold passed (< 6 meters)
        # 2. OR Heading alignment match (if current_step has a target exit heading)
        heading_completed = False
        if curr_heading is not None and 'target_heading' in current_step:
            heading_diff = abs((curr_heading - current_step['target_heading'] + 180) % 360 - 180)
            if heading_diff < 25 and dist_to_step < 50.0:  # Vehicle has completed turn alignment
                heading_completed = True

        if (dist_to_step <= 6.0 or heading_completed) and self.current_step_idx < len(self.route_steps) - 1:
            self.current_step_idx += 1
            current_step = self.route_steps[self.current_step_idx]
            dist_to_step = self._haversine(curr_lat, curr_lon, current_step['lat'], current_step['lon'])

        nav_type = current_step.get('type', 'straight')
        maneuver_text = current_step.get('instruction', 'Continue straight')
        nav_alert = current_step.get('alert', f"In {int(dist_to_step)}m: {maneuver_text}")

        return nav_type, nav_alert, maneuver_text, dist_to_step
