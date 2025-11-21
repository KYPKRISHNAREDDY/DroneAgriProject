"""
Drone Simulator Module
Simulates drone flight for precision agriculture
Works without actual hardware - pure software simulation
"""

import time
import math
import random
import threading
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Callable
from enum import Enum
import json


class DroneState(Enum):
    """Drone operational states"""
    IDLE = "idle"
    ARMED = "armed"
    TAKING_OFF = "taking_off"
    FLYING = "flying"
    HOVERING = "hovering"
    LANDING = "landing"
    MISSION = "mission"
    RETURNING = "returning"
    EMERGENCY = "emergency"


@dataclass
class GPSCoordinate:
    """GPS coordinate representation"""
    latitude: float
    longitude: float
    altitude: float = 0.0

    def distance_to(self, other: 'GPSCoordinate') -> float:
        """Calculate distance to another coordinate in meters"""
        R = 6371000  # Earth's radius in meters
        lat1, lon1 = math.radians(self.latitude), math.radians(self.longitude)
        lat2, lon2 = math.radians(other.latitude), math.radians(other.longitude)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

        horizontal_dist = R * c
        vertical_dist = abs(other.altitude - self.altitude)

        return math.sqrt(horizontal_dist**2 + vertical_dist**2)

    def to_dict(self) -> dict:
        return {
            'latitude': self.latitude,
            'longitude': self.longitude,
            'altitude': self.altitude
        }


@dataclass
class Waypoint:
    """Mission waypoint"""
    coordinate: GPSCoordinate
    action: str = "flyover"  # flyover, hover, capture, spray
    hover_time: float = 0.0

    def to_dict(self) -> dict:
        return {
            'coordinate': self.coordinate.to_dict(),
            'action': self.action,
            'hover_time': self.hover_time
        }


@dataclass
class DroneStatus:
    """Current drone status"""
    position: GPSCoordinate
    state: DroneState
    battery_percent: float
    speed: float  # m/s
    heading: float  # degrees
    mission_progress: float  # 0-100%

    def to_dict(self) -> dict:
        return {
            'position': self.position.to_dict(),
            'state': self.state.value,
            'battery_percent': round(self.battery_percent, 1),
            'speed': round(self.speed, 2),
            'heading': round(self.heading, 1),
            'mission_progress': round(self.mission_progress, 1)
        }


class DroneSimulator:
    """
    Agricultural Drone Simulator
    Simulates drone flight, navigation, and sensor data collection
    """

    def __init__(self, home_position: GPSCoordinate = None):
        # Default home position (sample agricultural field)
        if home_position is None:
            home_position = GPSCoordinate(
                latitude=17.3850,   # Hyderabad, India
                longitude=78.4867,
                altitude=0.0
            )

        self.home_position = home_position
        self.current_position = GPSCoordinate(
            home_position.latitude,
            home_position.longitude,
            home_position.altitude
        )

        # Drone specifications
        self.max_speed = 15.0  # m/s
        self.max_altitude = 120.0  # meters
        self.battery_capacity = 100.0
        self.battery_drain_rate = 0.05  # % per second while flying

        # Current state
        self.state = DroneState.IDLE
        self.battery_percent = 100.0
        self.speed = 0.0
        self.heading = 0.0
        self.mission_progress = 0.0

        # Mission data
        self.mission_waypoints: List[Waypoint] = []
        self.current_waypoint_index = 0
        self.captured_images: List[dict] = []

        # Threading
        self._running = False
        self._mission_thread: Optional[threading.Thread] = None

        # Callbacks
        self._on_status_update: Optional[Callable] = None
        self._on_image_captured: Optional[Callable] = None
        self._on_mission_complete: Optional[Callable] = None

    def set_callbacks(self,
                      on_status_update: Callable = None,
                      on_image_captured: Callable = None,
                      on_mission_complete: Callable = None):
        """Set callback functions for events"""
        self._on_status_update = on_status_update
        self._on_image_captured = on_image_captured
        self._on_mission_complete = on_mission_complete

    def get_status(self) -> DroneStatus:
        """Get current drone status"""
        return DroneStatus(
            position=self.current_position,
            state=self.state,
            battery_percent=self.battery_percent,
            speed=self.speed,
            heading=self.heading,
            mission_progress=self.mission_progress
        )

    def arm(self) -> bool:
        """Arm the drone for flight"""
        if self.state != DroneState.IDLE:
            print(f"Cannot arm: Drone is in {self.state.value} state")
            return False

        if self.battery_percent < 20:
            print("Cannot arm: Battery too low")
            return False

        self.state = DroneState.ARMED
        print("Drone armed successfully")
        self._notify_status_update()
        return True

    def disarm(self) -> bool:
        """Disarm the drone"""
        if self.state not in [DroneState.ARMED, DroneState.IDLE]:
            print(f"Cannot disarm: Drone is in {self.state.value} state")
            return False

        self.state = DroneState.IDLE
        print("Drone disarmed")
        self._notify_status_update()
        return True

    def takeoff(self, target_altitude: float = 10.0) -> bool:
        """Take off to specified altitude"""
        if self.state != DroneState.ARMED:
            print("Cannot takeoff: Drone not armed")
            return False

        target_altitude = min(target_altitude, self.max_altitude)
        self.state = DroneState.TAKING_OFF
        print(f"Taking off to {target_altitude}m altitude...")

        # Simulate takeoff
        while self.current_position.altitude < target_altitude:
            self.current_position.altitude += 0.5
            self.speed = 2.0
            self.battery_percent -= self.battery_drain_rate * 0.1
            self._notify_status_update()
            time.sleep(0.1)

        self.state = DroneState.HOVERING
        self.speed = 0.0
        print(f"Reached altitude: {self.current_position.altitude}m")
        self._notify_status_update()
        return True

    def land(self) -> bool:
        """Land the drone"""
        if self.state not in [DroneState.HOVERING, DroneState.FLYING, DroneState.RETURNING]:
            print(f"Cannot land: Drone is in {self.state.value} state")
            return False

        self.state = DroneState.LANDING
        print("Landing...")

        while self.current_position.altitude > 0.1:
            self.current_position.altitude -= 0.3
            self.speed = 1.5
            self.battery_percent -= self.battery_drain_rate * 0.1
            self._notify_status_update()
            time.sleep(0.1)

        self.current_position.altitude = 0.0
        self.state = DroneState.IDLE
        self.speed = 0.0
        print("Landed successfully")
        self._notify_status_update()
        return True

    def goto(self, target: GPSCoordinate, speed: float = None) -> bool:
        """Fly to a specific GPS coordinate"""
        if self.state not in [DroneState.HOVERING, DroneState.FLYING, DroneState.MISSION]:
            print(f"Cannot navigate: Drone is in {self.state.value} state")
            return False

        if speed is None:
            speed = self.max_speed * 0.7

        speed = min(speed, self.max_speed)
        self.state = DroneState.FLYING

        distance = self.current_position.distance_to(target)
        print(f"Flying to target ({distance:.1f}m away)...")

        # Calculate heading
        dlat = target.latitude - self.current_position.latitude
        dlon = target.longitude - self.current_position.longitude
        self.heading = math.degrees(math.atan2(dlon, dlat)) % 360

        # Simulate flight
        steps = max(int(distance / (speed * 0.1)), 1)
        lat_step = (target.latitude - self.current_position.latitude) / steps
        lon_step = (target.longitude - self.current_position.longitude) / steps
        alt_step = (target.altitude - self.current_position.altitude) / steps

        for i in range(steps):
            if self.battery_percent < 10:
                print("WARNING: Low battery! Returning to home...")
                self.return_to_home()
                return False

            self.current_position.latitude += lat_step
            self.current_position.longitude += lon_step
            self.current_position.altitude += alt_step
            self.speed = speed
            self.battery_percent -= self.battery_drain_rate * 0.1
            self._notify_status_update()
            time.sleep(0.1)

        self.current_position = GPSCoordinate(
            target.latitude,
            target.longitude,
            target.altitude
        )
        self.state = DroneState.HOVERING
        self.speed = 0.0
        self._notify_status_update()
        return True

    def return_to_home(self) -> bool:
        """Return to home position"""
        print("Returning to home...")
        self.state = DroneState.RETURNING

        home_at_altitude = GPSCoordinate(
            self.home_position.latitude,
            self.home_position.longitude,
            self.current_position.altitude
        )

        self.goto(home_at_altitude)
        self.land()
        return True

    def capture_image(self) -> dict:
        """Simulate capturing an image at current position"""
        image_data = {
            'timestamp': time.time(),
            'position': self.current_position.to_dict(),
            'image_id': f"IMG_{int(time.time())}_{random.randint(1000, 9999)}",
            'resolution': '4000x3000',
            'type': 'multispectral'
        }

        self.captured_images.append(image_data)
        print(f"Image captured: {image_data['image_id']}")

        if self._on_image_captured:
            self._on_image_captured(image_data)

        return image_data

    def create_survey_mission(self,
                              field_bounds: List[Tuple[float, float]],
                              altitude: float = 30.0,
                              overlap: float = 0.7) -> List[Waypoint]:
        """
        Create a survey mission for a field
        field_bounds: List of (lat, lon) tuples defining field corners
        """
        if len(field_bounds) < 3:
            print("Need at least 3 points to define field")
            return []

        # Calculate bounding box
        lats = [p[0] for p in field_bounds]
        lons = [p[1] for p in field_bounds]
        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)

        # Calculate grid spacing based on altitude and overlap
        # Assume 60-degree FOV camera
        fov_rad = math.radians(60)
        ground_width = 2 * altitude * math.tan(fov_rad / 2)
        spacing = ground_width * (1 - overlap)

        # Convert spacing to degrees (approximate)
        lat_spacing = spacing / 111000  # meters to degrees latitude
        lon_spacing = spacing / (111000 * math.cos(math.radians((min_lat + max_lat) / 2)))

        # Generate waypoints in a lawn-mower pattern
        waypoints = []
        current_lat = min_lat
        direction = 1

        while current_lat <= max_lat:
            if direction == 1:
                lon_range = [min_lon, max_lon]
            else:
                lon_range = [max_lon, min_lon]

            for lon in [lon_range[0], lon_range[1]]:
                wp = Waypoint(
                    coordinate=GPSCoordinate(current_lat, lon, altitude),
                    action="capture",
                    hover_time=1.0
                )
                waypoints.append(wp)

            current_lat += lat_spacing
            direction *= -1

        self.mission_waypoints = waypoints
        print(f"Survey mission created with {len(waypoints)} waypoints")
        return waypoints

    def set_mission(self, waypoints: List[Waypoint]):
        """Set mission waypoints"""
        self.mission_waypoints = waypoints
        self.current_waypoint_index = 0
        self.mission_progress = 0.0
        print(f"Mission set with {len(waypoints)} waypoints")

    def start_mission(self) -> bool:
        """Start executing the loaded mission"""
        if not self.mission_waypoints:
            print("No mission loaded")
            return False

        if self.state == DroneState.IDLE:
            self.arm()
            time.sleep(0.5)
            self.takeoff(self.mission_waypoints[0].coordinate.altitude)

        self._running = True
        self._mission_thread = threading.Thread(target=self._execute_mission)
        self._mission_thread.start()
        return True

    def _execute_mission(self):
        """Execute mission waypoints"""
        self.state = DroneState.MISSION
        total_waypoints = len(self.mission_waypoints)

        for i, waypoint in enumerate(self.mission_waypoints):
            if not self._running:
                print("Mission aborted")
                break

            self.current_waypoint_index = i
            self.mission_progress = (i / total_waypoints) * 100

            print(f"Navigating to waypoint {i+1}/{total_waypoints}")
            self.goto(waypoint.coordinate)

            if waypoint.action == "hover":
                print(f"Hovering for {waypoint.hover_time}s")
                time.sleep(waypoint.hover_time)
            elif waypoint.action == "capture":
                self.capture_image()
                time.sleep(0.5)
            elif waypoint.action == "spray":
                print("Activating sprayer...")
                time.sleep(1.0)

        self.mission_progress = 100.0
        print("Mission complete!")

        if self._on_mission_complete:
            self._on_mission_complete(self.captured_images)

        self.return_to_home()
        self._running = False

    def abort_mission(self):
        """Abort current mission"""
        self._running = False
        print("Mission abort requested")
        self.return_to_home()

    def _notify_status_update(self):
        """Notify status update callback"""
        if self._on_status_update:
            self._on_status_update(self.get_status())

    def get_mission_summary(self) -> dict:
        """Get mission summary"""
        return {
            'total_waypoints': len(self.mission_waypoints),
            'current_waypoint': self.current_waypoint_index,
            'progress': self.mission_progress,
            'images_captured': len(self.captured_images),
            'battery_remaining': self.battery_percent,
            'state': self.state.value
        }


# Demo function
def run_demo():
    """Run a demonstration of the drone simulator"""
    print("=" * 50)
    print("DRONE SIMULATOR DEMO")
    print("=" * 50)

    # Create drone at sample location
    drone = DroneSimulator()

    # Define a sample agricultural field (approximately 100m x 100m)
    field_bounds = [
        (17.3850, 78.4867),  # Southwest corner
        (17.3850, 78.4877),  # Southeast corner
        (17.3860, 78.4877),  # Northeast corner
        (17.3860, 78.4867),  # Northwest corner
    ]

    # Create survey mission
    drone.create_survey_mission(field_bounds, altitude=30.0)

    # Execute mission
    print("\nStarting mission...")
    drone.arm()
    time.sleep(1)
    drone.takeoff(30)

    # Fly to first waypoint and capture
    if drone.mission_waypoints:
        drone.goto(drone.mission_waypoints[0].coordinate)
        drone.capture_image()

    # Return home
    drone.return_to_home()

    print("\n" + "=" * 50)
    print("MISSION SUMMARY")
    print("=" * 50)
    print(json.dumps(drone.get_mission_summary(), indent=2))


if __name__ == "__main__":
    run_demo()
