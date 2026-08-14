import json
import os
from config import DATA_DIR

class NavDirector:
    def __init__(self, destination="downtown"):
        self.destination = destination.lower()
        self.route_file = os.path.join(DATA_DIR, 'route_mock.json')
        self.route_data = {}
        self.load_route()
        
    def load_route(self):
        try:
            if os.path.exists(self.route_file):
                with open(self.route_file, 'r') as f:
                    self.route_data = json.load(f)
            else:
                print(f"⚠️ Warning: Route file not found at {self.route_file}")
        except Exception as e:
            print(f"⚠️ Error loading route file: {e}")
            
    def get_current_nav_state(self, current_frame):
        """
        Returns (nav_type, alert_text) based on the current frame index and destination.
        Default is ('straight', 'Route Active. Follow navigation line.') if not matched.
        """
        route_timeline = self.route_data.get(self.destination, [])
        for item in route_timeline:
            if item['start_frame'] <= current_frame <= item['end_frame']:
                return item['type'], item['alert']
        return "straight", "Route Active. Follow navigation line."
