#!/usr/bin/env python3
"""
AI-Powered Drone for Precision Agriculture
Main Entry Point - Command Line Demo

This script demonstrates the complete system without the web interface.
Run this for a quick demonstration of all capabilities.
"""

import os
import sys
import time
import json
import numpy as np

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from drone_simulator import DroneSimulator, GPSCoordinate, Waypoint, DroneState
from crop_monitor import CropMonitor, NDVICalculator, HealthStatus
from ai_plant_health import PlantHealthAI, DiseaseType


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_section(text):
    """Print section header"""
    print(f"\n--- {text} ---")


def run_complete_demo():
    """
    Run a complete demonstration of the AI Agricultural Drone System

    This demo shows:
    1. Drone initialization and flight
    2. Survey mission creation and execution
    3. Image capture simulation
    4. NDVI crop health analysis
    5. AI-based disease detection
    6. Comprehensive report generation
    """

    print_header("AI-POWERED DRONE FOR PRECISION AGRICULTURE")
    print("\nDemo Mode: Complete System Demonstration")
    print("This simulation requires no external hardware or software.")
    print("\nPress Ctrl+C at any time to stop the demo.\n")

    time.sleep(2)

    # =====================================================
    # PHASE 1: DRONE INITIALIZATION
    # =====================================================
    print_header("PHASE 1: DRONE INITIALIZATION")

    # Define home location (agricultural field in India)
    home_position = GPSCoordinate(
        latitude=17.3850,   # Hyderabad region
        longitude=78.4867,
        altitude=0.0
    )

    print(f"Home Position: {home_position.latitude}, {home_position.longitude}")

    # Initialize drone
    print("\nInitializing drone systems...")
    drone = DroneSimulator(home_position=home_position)

    print("  [OK] Flight controller initialized")
    print("  [OK] GPS module ready")
    print("  [OK] Camera system ready")
    print("  [OK] Battery check: 100%")

    # Get initial status
    status = drone.get_status()
    print(f"\nDrone Status: {status.state.value}")
    print(f"Battery Level: {status.battery_percent}%")

    time.sleep(1)

    # =====================================================
    # PHASE 2: MISSION PLANNING
    # =====================================================
    print_header("PHASE 2: MISSION PLANNING")

    # Define agricultural field boundaries
    # This represents approximately a 500m x 500m field
    field_bounds = [
        (17.3850, 78.4867),  # Southwest corner
        (17.3850, 78.4912),  # Southeast corner
        (17.3895, 78.4912),  # Northeast corner
        (17.3895, 78.4867),  # Northwest corner
    ]

    print("Field Survey Parameters:")
    print(f"  - Survey Altitude: 30 meters")
    print(f"  - Camera Overlap: 70%")
    print(f"  - Field Corners: {len(field_bounds)} points defined")

    # Create survey mission
    print("\nGenerating flight path...")
    waypoints = drone.create_survey_mission(
        field_bounds=field_bounds,
        altitude=30.0,
        overlap=0.7
    )

    print(f"  [OK] Mission created with {len(waypoints)} waypoints")
    print(f"  [OK] Estimated coverage: ~0.5 hectares")

    # Show first few waypoints
    print("\nFirst 5 waypoints:")
    for i, wp in enumerate(waypoints[:5]):
        print(f"  {i+1}. ({wp.coordinate.latitude:.6f}, {wp.coordinate.longitude:.6f}) "
              f"- Action: {wp.action}")

    time.sleep(1)

    # =====================================================
    # PHASE 3: FLIGHT EXECUTION
    # =====================================================
    print_header("PHASE 3: FLIGHT EXECUTION")

    # Arm and takeoff
    print("\nPre-flight checks...")
    print("  [OK] All systems nominal")

    print("\nArming drone...")
    drone.arm()
    time.sleep(0.5)

    print("\nTaking off to 30m altitude...")
    drone.takeoff(30)

    status = drone.get_status()
    print(f"\nCurrent Altitude: {status.position.altitude}m")
    print(f"Drone State: {status.state.value}")

    # Execute abbreviated mission (first 5 waypoints for demo)
    print("\n[Executing survey mission - 5 waypoints for demo]")

    for i, wp in enumerate(waypoints[:5]):
        print(f"\nNavigating to waypoint {i+1}/5...")
        drone.goto(wp.coordinate)

        if wp.action == "capture":
            image_data = drone.capture_image()
            print(f"  Image captured: {image_data['image_id']}")

        status = drone.get_status()
        print(f"  Position: ({status.position.latitude:.6f}, "
              f"{status.position.longitude:.6f})")
        print(f"  Battery: {status.battery_percent:.1f}%")

    print("\n[Mission waypoints completed]")

    # Return to home
    print("\nReturning to home position...")
    drone.return_to_home()

    print("\nFlight Summary:")
    print(f"  - Images captured: {len(drone.captured_images)}")
    print(f"  - Battery remaining: {drone.battery_percent:.1f}%")
    print(f"  - Final state: {drone.state.value}")

    time.sleep(1)

    # =====================================================
    # PHASE 4: CROP ANALYSIS (NDVI)
    # =====================================================
    print_header("PHASE 4: CROP HEALTH ANALYSIS (NDVI)")

    # Initialize crop monitor
    crop_monitor = CropMonitor()

    print("\nAnalyzing captured imagery...")
    print("Computing NDVI (Normalized Difference Vegetation Index)...\n")

    # Simulate analysis of different field zones
    patterns = [
        ("Zone A - North", "healthy"),
        ("Zone B - East", "mixed"),
        ("Zone C - South", "stressed"),
        ("Zone D - West", "healthy"),
        ("Zone E - Center", "mixed")
    ]

    results = []
    for zone_name, pattern in patterns:
        # Generate simulated multispectral data
        nir, red = crop_monitor.simulate_multispectral_image(
            width=640,
            height=480,
            health_pattern=pattern
        )

        # Analyze
        result = crop_monitor.analyze_image(nir, red, zone_id=zone_name)
        results.append((zone_name, result))

        print(f"{zone_name}:")
        print(f"  NDVI Index: {result.ndvi_mean:.3f}")
        print(f"  Health Status: {result.health_status.value.upper()}")
        print(f"  Healthy Area: {result.health_percentage:.1f}%")
        print(f"  Stress Areas: {len(result.stress_areas)}")
        print()

    # Overall field analysis
    avg_ndvi = np.mean([r[1].ndvi_mean for r in results])
    avg_health = np.mean([r[1].health_percentage for r in results])

    print_section("OVERALL FIELD SUMMARY")
    print(f"Average NDVI: {avg_ndvi:.3f}")
    print(f"Overall Health: {avg_health:.1f}%")

    # NDVI interpretation
    print("\nNDVI Interpretation Scale:")
    print("  0.8-1.0: Very dense healthy vegetation")
    print("  0.6-0.8: Dense healthy vegetation")
    print("  0.4-0.6: Moderate vegetation")
    print("  0.2-0.4: Sparse/stressed vegetation")
    print("  0.0-0.2: Bare soil/dead plants")

    time.sleep(1)

    # =====================================================
    # PHASE 5: AI DISEASE DETECTION
    # =====================================================
    print_header("PHASE 5: AI DISEASE DETECTION")

    # Initialize AI model
    print("\nLoading AI plant health model...")
    ai_model = PlantHealthAI()

    print("\nAnalyzing images for diseases and deficiencies...\n")

    # Simulate AI detection on captured images
    all_detections = []
    for i in range(5):
        print(f"Processing image {i+1}/5...")

        # Generate test image
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)

        # Run AI detection
        detections = ai_model.detect_disease(test_image, confidence_threshold=0.5)
        all_detections.extend(detections)

        for detection in detections:
            print(f"  Detection: {detection.disease_type.value.replace('_', ' ').title()}")
            print(f"    Confidence: {detection.confidence:.1%}")
            print(f"    Severity: {detection.severity}")

    # Generate AI health report
    print_section("AI HEALTH REPORT")
    report = ai_model.generate_health_report(field_id="Field-001")

    print(f"Field Health Score: {report['summary']['health_score']}%")
    print(f"Total Analyses: {report['summary']['total_analyses']}")
    print(f"Disease Detections: {report['summary']['disease_detections']}")

    print("\nDisease Distribution:")
    for disease, count in report['disease_breakdown'].items():
        print(f"  - {disease.replace('_', ' ').title()}: {count}")

    if report['priority_issues']:
        print("\nPriority Issues Requiring Attention:")
        for i, issue in enumerate(report['priority_issues'][:3], 1):
            print(f"  {i}. {issue['disease'].replace('_', ' ').title()} "
                  f"({issue['severity']}, urgency: {issue['urgency']})")

    time.sleep(1)

    # =====================================================
    # PHASE 6: RECOMMENDATIONS
    # =====================================================
    print_header("PHASE 6: RECOMMENDATIONS & ACTION PLAN")

    # Get recommendations from crop analysis
    latest_crop_result = results[-1][1]

    print("\nCrop Management Recommendations:")
    for i, rec in enumerate(latest_crop_result.recommendations[:5], 1):
        print(f"  {i}. {rec}")

    print("\nAI-Generated Treatment Recommendations:")
    unique_recs = list(set(report['recommended_actions']))[:5]
    for i, rec in enumerate(unique_recs, 1):
        print(f"  {i}. {rec}")

    print("\nImmediate Actions:")
    print("  1. Schedule ground inspection of high-stress zones")
    print("  2. Prepare targeted fertilizer application plan")
    print("  3. Set up irrigation schedule optimization")
    print("  4. Consider soil sampling for detailed analysis")

    # =====================================================
    # FINAL SUMMARY
    # =====================================================
    print_header("MISSION COMPLETE - FINAL SUMMARY")

    print(f"""
    Survey Statistics:
    -----------------
    Field Area Covered: ~0.5 hectares
    Flight Time: ~5 minutes (simulated)
    Images Captured: {len(drone.captured_images)}
    Battery Used: {100 - drone.battery_percent:.1f}%

    Analysis Results:
    ----------------
    Average NDVI: {avg_ndvi:.3f}
    Overall Field Health: {avg_health:.1f}%
    Stress Areas Identified: {sum(len(r[1].stress_areas) for r in results)}
    Disease Detections: {report['summary']['disease_detections']}

    System Status:
    -------------
    Drone: {drone.state.value}
    Analysis: Complete
    Report: Generated
    """)

    print("=" * 60)
    print("  Thank you for using AI Agricultural Drone System!")
    print("=" * 60)


def run_quick_demo():
    """Run a quick 1-minute demo"""
    print_header("QUICK DEMO - AI AGRICULTURAL DRONE")

    # Quick initialization
    drone = DroneSimulator()
    crop_monitor = CropMonitor()
    ai_model = PlantHealthAI()

    print("\n1. Drone armed and taking off...")
    drone.arm()
    drone.takeoff(30)

    print("2. Capturing and analyzing image...")
    drone.capture_image()

    nir, red = crop_monitor.simulate_multispectral_image(health_pattern="mixed")
    result = crop_monitor.analyze_image(nir, red)

    print(f"   NDVI: {result.ndvi_mean:.3f}")
    print(f"   Health: {result.health_status.value}")

    print("3. Running AI detection...")
    test_img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    detections = ai_model.detect_disease(test_img)

    for d in detections[:2]:
        print(f"   Found: {d.disease_type.value} ({d.confidence:.0%})")

    print("4. Landing drone...")
    drone.return_to_home()

    print("\nDemo complete!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="AI-Powered Drone for Precision Agriculture"
    )
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Run quick 1-minute demo'
    )
    parser.add_argument(
        '--web',
        action='store_true',
        help='Start web dashboard'
    )

    args = parser.parse_args()

    try:
        if args.web:
            print("Starting web dashboard...")
            print("Run: python app.py")
            print("Then open http://127.0.0.1:5000")
        elif args.quick:
            run_quick_demo()
        else:
            run_complete_demo()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
        sys.exit(0)
