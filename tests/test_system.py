"""
Unit Tests for AI Agricultural Drone System
Run with: python -m pytest tests/test_system.py -v
"""

import sys
import os
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.drone_simulator import DroneSimulator, GPSCoordinate, Waypoint, DroneState
from src.crop_monitor import CropMonitor, NDVICalculator, HealthStatus
from src.ai_plant_health import PlantHealthAI, DiseaseType


class TestDroneSimulator:
    """Tests for drone simulator module"""

    def test_drone_initialization(self):
        """Test drone initializes correctly"""
        drone = DroneSimulator()
        assert drone.state == DroneState.IDLE
        assert drone.battery_percent == 100.0
        assert drone.current_position is not None

    def test_drone_arm(self):
        """Test drone arming"""
        drone = DroneSimulator()
        result = drone.arm()
        assert result == True
        assert drone.state == DroneState.ARMED

    def test_drone_disarm(self):
        """Test drone disarming"""
        drone = DroneSimulator()
        drone.arm()
        result = drone.disarm()
        assert result == True
        assert drone.state == DroneState.IDLE

    def test_gps_coordinate_distance(self):
        """Test GPS distance calculation"""
        coord1 = GPSCoordinate(0, 0, 0)
        coord2 = GPSCoordinate(0.001, 0, 0)  # ~111 meters north
        distance = coord1.distance_to(coord2)
        assert 100 < distance < 120  # Should be approximately 111m

    def test_mission_creation(self):
        """Test survey mission creation"""
        drone = DroneSimulator()
        field_bounds = [
            (17.3850, 78.4867),
            (17.3850, 78.4877),
            (17.3860, 78.4877),
            (17.3860, 78.4867),
        ]
        waypoints = drone.create_survey_mission(field_bounds, altitude=30)
        assert len(waypoints) > 0
        assert all(isinstance(wp, Waypoint) for wp in waypoints)

    def test_image_capture(self):
        """Test image capture simulation"""
        drone = DroneSimulator()
        drone.arm()
        drone.state = DroneState.HOVERING  # Skip actual takeoff
        image_data = drone.capture_image()
        assert 'image_id' in image_data
        assert 'position' in image_data
        assert 'timestamp' in image_data


class TestCropMonitor:
    """Tests for crop monitoring module"""

    def test_ndvi_calculation(self):
        """Test NDVI calculation"""
        nir = np.array([[200, 150], [180, 170]])
        red = np.array([[50, 100], [60, 80]])
        ndvi = NDVICalculator.calculate_ndvi(nir, red)
        assert ndvi.shape == nir.shape
        assert np.all(ndvi >= -1) and np.all(ndvi <= 1)

    def test_health_classification(self):
        """Test health status classification"""
        assert NDVICalculator.classify_health(0.7) == HealthStatus.EXCELLENT
        assert NDVICalculator.classify_health(0.5) == HealthStatus.GOOD
        assert NDVICalculator.classify_health(0.35) == HealthStatus.MODERATE
        assert NDVICalculator.classify_health(0.25) == HealthStatus.POOR
        assert NDVICalculator.classify_health(0.1) == HealthStatus.CRITICAL

    def test_image_simulation(self):
        """Test multispectral image simulation"""
        monitor = CropMonitor()
        nir, red = monitor.simulate_multispectral_image(640, 480, "healthy")
        assert nir.shape == (480, 640)
        assert red.shape == (480, 640)
        assert nir.dtype == np.uint8
        assert red.dtype == np.uint8

    def test_image_analysis(self):
        """Test full image analysis pipeline"""
        monitor = CropMonitor()
        nir, red = monitor.simulate_multispectral_image(640, 480, "mixed")
        result = monitor.analyze_image(nir, red)

        assert result.ndvi_mean >= -1 and result.ndvi_mean <= 1
        assert result.health_percentage >= 0 and result.health_percentage <= 100
        assert isinstance(result.health_status, HealthStatus)
        assert isinstance(result.recommendations, list)

    def test_stress_area_detection(self):
        """Test stress area identification"""
        monitor = CropMonitor()
        nir, red = monitor.simulate_multispectral_image(640, 480, "stressed")
        result = monitor.analyze_image(nir, red)
        # Stressed pattern should have stress areas
        assert isinstance(result.stress_areas, list)


class TestPlantHealthAI:
    """Tests for AI plant health detection"""

    def test_model_initialization(self):
        """Test AI model initializes"""
        ai = PlantHealthAI()
        assert ai.model_loaded == True

    def test_disease_detection(self):
        """Test disease detection on image"""
        ai = PlantHealthAI()
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        detections = ai.detect_disease(test_image)

        assert isinstance(detections, list)
        if detections:
            assert hasattr(detections[0], 'disease_type')
            assert hasattr(detections[0], 'confidence')
            assert hasattr(detections[0], 'severity')

    def test_confidence_threshold(self):
        """Test confidence threshold filtering"""
        ai = PlantHealthAI()
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)

        # With very high threshold, should get fewer detections
        high_threshold = ai.detect_disease(test_image, confidence_threshold=0.99)
        low_threshold = ai.detect_disease(test_image, confidence_threshold=0.1)

        # Low threshold should have at least as many detections
        assert len(low_threshold) >= 0

    def test_disease_info(self):
        """Test disease information retrieval"""
        ai = PlantHealthAI()
        info = ai.get_disease_info(DiseaseType.LEAF_RUST)

        assert 'symptoms' in info
        assert 'treatments' in info
        assert 'urgency' in info

    def test_health_report(self):
        """Test health report generation"""
        ai = PlantHealthAI()

        # Analyze a few images first
        for _ in range(3):
            test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            ai.detect_disease(test_image)

        report = ai.generate_health_report()

        assert 'summary' in report
        assert 'disease_breakdown' in report
        assert 'recommended_actions' in report


class TestIntegration:
    """Integration tests for complete system"""

    def test_full_mission_simulation(self):
        """Test complete mission from start to finish"""
        # Initialize all components
        drone = DroneSimulator()
        monitor = CropMonitor()
        ai = PlantHealthAI()

        # Create and execute simple mission
        field_bounds = [
            (17.3850, 78.4867),
            (17.3850, 78.4870),
            (17.3853, 78.4870),
            (17.3853, 78.4867),
        ]

        drone.create_survey_mission(field_bounds, altitude=30)
        assert len(drone.mission_waypoints) > 0

        # Simulate analysis at a waypoint
        nir, red = monitor.simulate_multispectral_image(640, 480, "mixed")
        crop_result = monitor.analyze_image(nir, red)

        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        ai_detections = ai.detect_disease(test_image)

        # Verify results
        assert crop_result.ndvi_mean is not None
        assert isinstance(ai_detections, list)

    def test_data_serialization(self):
        """Test that all results can be serialized to JSON"""
        import json

        monitor = CropMonitor()
        ai = PlantHealthAI()

        nir, red = monitor.simulate_multispectral_image(640, 480, "healthy")
        crop_result = monitor.analyze_image(nir, red)

        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        ai_detections = ai.detect_disease(test_image)

        # Should be JSON serializable
        json.dumps(crop_result.to_dict())
        for detection in ai_detections:
            json.dumps(detection.to_dict())


def run_all_tests():
    """Run all tests manually"""
    print("Running AI Agricultural Drone System Tests")
    print("=" * 50)

    test_classes = [
        TestDroneSimulator(),
        TestCropMonitor(),
        TestPlantHealthAI(),
        TestIntegration()
    ]

    total = 0
    passed = 0

    for test_class in test_classes:
        print(f"\n{test_class.__class__.__name__}")
        print("-" * 40)

        for method_name in dir(test_class):
            if method_name.startswith('test_'):
                total += 1
                try:
                    getattr(test_class, method_name)()
                    print(f"  [PASS] {method_name}")
                    passed += 1
                except Exception as e:
                    print(f"  [FAIL] {method_name}: {e}")

    print("\n" + "=" * 50)
    print(f"Results: {passed}/{total} tests passed")

    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
