"""
Flask Web Dashboard for AI-Powered Agricultural Drone System
Main application entry point
"""

import os
import sys
import json
import time
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, request

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from drone_simulator import DroneSimulator, GPSCoordinate, Waypoint
from crop_monitor import CropMonitor, NDVICalculator
from ai_plant_health import PlantHealthAI, DiseaseType
import numpy as np

app = Flask(__name__)

# Global instances
drone = None
crop_monitor = None
ai_model = None
mission_data = {
    'status': 'idle',
    'progress': 0,
    'captured_images': [],
    'analysis_results': [],
    'flight_log': []
}


def initialize_system():
    """Initialize all system components"""
    global drone, crop_monitor, ai_model

    print("Initializing Agricultural Drone System...")

    # Initialize drone at sample location (Hyderabad, India)
    drone = DroneSimulator(
        home_position=GPSCoordinate(
            latitude=17.3850,
            longitude=78.4867,
            altitude=0.0
        )
    )

    # Set up drone callbacks
    drone.set_callbacks(
        on_status_update=on_drone_status_update,
        on_image_captured=on_image_captured,
        on_mission_complete=on_mission_complete
    )

    # Initialize crop monitoring system
    crop_monitor = CropMonitor()

    # Initialize AI model
    ai_model = PlantHealthAI()

    print("System initialized successfully!")


def on_drone_status_update(status):
    """Callback for drone status updates"""
    mission_data['current_status'] = status.to_dict()
    log_entry = {
        'timestamp': time.time(),
        'event': 'status_update',
        'data': status.to_dict()
    }
    mission_data['flight_log'].append(log_entry)


def on_image_captured(image_data):
    """Callback when drone captures an image"""
    mission_data['captured_images'].append(image_data)

    # Simulate image analysis
    if crop_monitor:
        # Generate simulated multispectral data
        nir, red = crop_monitor.simulate_multispectral_image(
            width=640,
            height=480,
            health_pattern=np.random.choice(['healthy', 'mixed', 'stressed'])
        )

        # Analyze crop health
        result = crop_monitor.analyze_image(nir, red)
        mission_data['analysis_results'].append({
            'image_id': image_data['image_id'],
            'analysis': result.to_dict()
        })

        # Run AI detection
        if ai_model:
            test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            detections = ai_model.detect_disease(test_image)
            if detections:
                mission_data['analysis_results'][-1]['ai_detection'] = [
                    d.to_dict() for d in detections
                ]


def on_mission_complete(captured_images):
    """Callback when mission is complete"""
    mission_data['status'] = 'completed'
    mission_data['progress'] = 100
    mission_data['completion_time'] = time.time()


# Routes
@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/api/status')
def get_status():
    """Get current system status"""
    if drone:
        status = drone.get_status()
        return jsonify({
            'drone': status.to_dict(),
            'mission': mission_data['status'],
            'progress': mission_data.get('progress', 0),
            'images_captured': len(mission_data['captured_images']),
            'timestamp': time.time()
        })
    return jsonify({'error': 'System not initialized'})


@app.route('/api/drone/arm', methods=['POST'])
def arm_drone():
    """Arm the drone"""
    if drone:
        success = drone.arm()
        return jsonify({'success': success, 'state': drone.state.value})
    return jsonify({'error': 'Drone not initialized'})


@app.route('/api/drone/disarm', methods=['POST'])
def disarm_drone():
    """Disarm the drone"""
    if drone:
        success = drone.disarm()
        return jsonify({'success': success, 'state': drone.state.value})
    return jsonify({'error': 'Drone not initialized'})


@app.route('/api/drone/takeoff', methods=['POST'])
def takeoff():
    """Command drone to take off"""
    if drone:
        data = request.get_json() or {}
        altitude = data.get('altitude', 30)

        def takeoff_thread():
            drone.takeoff(altitude)

        thread = threading.Thread(target=takeoff_thread)
        thread.start()

        return jsonify({'success': True, 'target_altitude': altitude})
    return jsonify({'error': 'Drone not initialized'})


@app.route('/api/drone/land', methods=['POST'])
def land():
    """Command drone to land"""
    if drone:
        def land_thread():
            drone.land()

        thread = threading.Thread(target=land_thread)
        thread.start()

        return jsonify({'success': True})
    return jsonify({'error': 'Drone not initialized'})


@app.route('/api/drone/return-home', methods=['POST'])
def return_home():
    """Command drone to return to home"""
    if drone:
        def rth_thread():
            drone.return_to_home()

        thread = threading.Thread(target=rth_thread)
        thread.start()

        return jsonify({'success': True})
    return jsonify({'error': 'Drone not initialized'})


@app.route('/api/mission/create', methods=['POST'])
def create_mission():
    """Create a survey mission"""
    if not drone:
        return jsonify({'error': 'Drone not initialized'})

    data = request.get_json() or {}

    # Default field bounds if not provided
    field_bounds = data.get('field_bounds', [
        (17.3850, 78.4867),
        (17.3850, 78.4877),
        (17.3860, 78.4877),
        (17.3860, 78.4867),
    ])

    altitude = data.get('altitude', 30)
    overlap = data.get('overlap', 0.7)

    waypoints = drone.create_survey_mission(field_bounds, altitude, overlap)

    mission_data['status'] = 'planned'
    mission_data['waypoints'] = [wp.to_dict() for wp in waypoints]

    return jsonify({
        'success': True,
        'waypoint_count': len(waypoints),
        'waypoints': mission_data['waypoints']
    })


@app.route('/api/mission/start', methods=['POST'])
def start_mission():
    """Start the planned mission"""
    if not drone:
        return jsonify({'error': 'Drone not initialized'})

    if not drone.mission_waypoints:
        return jsonify({'error': 'No mission planned'})

    mission_data['status'] = 'running'
    mission_data['start_time'] = time.time()
    mission_data['captured_images'] = []
    mission_data['analysis_results'] = []
    mission_data['flight_log'] = []

    # Start mission in background
    drone.start_mission()

    return jsonify({'success': True, 'status': 'mission_started'})


@app.route('/api/mission/abort', methods=['POST'])
def abort_mission():
    """Abort current mission"""
    if drone:
        drone.abort_mission()
        mission_data['status'] = 'aborted'
        return jsonify({'success': True})
    return jsonify({'error': 'Drone not initialized'})


@app.route('/api/mission/summary')
def mission_summary():
    """Get mission summary"""
    if drone:
        return jsonify({
            'drone_summary': drone.get_mission_summary(),
            'captured_images': len(mission_data['captured_images']),
            'analysis_results': len(mission_data['analysis_results']),
            'status': mission_data['status']
        })
    return jsonify({'error': 'Drone not initialized'})


@app.route('/api/analysis/results')
def get_analysis_results():
    """Get crop analysis results"""
    return jsonify({
        'results': mission_data['analysis_results'],
        'count': len(mission_data['analysis_results'])
    })


@app.route('/api/analysis/report')
def get_crop_report():
    """Get comprehensive crop analysis report"""
    if crop_monitor:
        report = crop_monitor.generate_field_report()
        return jsonify(report)
    return jsonify({'error': 'Crop monitor not initialized'})


@app.route('/api/ai/health-report')
def get_ai_health_report():
    """Get AI-generated health report"""
    if ai_model:
        report = ai_model.generate_health_report()
        return jsonify(report)
    return jsonify({'error': 'AI model not initialized'})


@app.route('/api/analyze-image', methods=['POST'])
def analyze_single_image():
    """Analyze a single image"""
    if not crop_monitor or not ai_model:
        return jsonify({'error': 'System not initialized'})

    data = request.get_json() or {}
    pattern = data.get('pattern', 'mixed')

    # Generate and analyze simulated image
    nir, red = crop_monitor.simulate_multispectral_image(
        width=640,
        height=480,
        health_pattern=pattern
    )

    # Crop analysis
    crop_result = crop_monitor.analyze_image(nir, red)

    # AI detection
    test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    ai_detections = ai_model.detect_disease(test_image)

    return jsonify({
        'crop_analysis': crop_result.to_dict(),
        'ai_detections': [d.to_dict() for d in ai_detections],
        'timestamp': time.time()
    })


@app.route('/api/demo/run', methods=['POST'])
def run_demo():
    """Run a complete demo mission"""
    global mission_data

    if not drone:
        return jsonify({'error': 'System not initialized'})

    # Reset mission data
    mission_data = {
        'status': 'running',
        'progress': 0,
        'captured_images': [],
        'analysis_results': [],
        'flight_log': []
    }

    def demo_thread():
        try:
            # Create simple mission
            field_bounds = [
                (17.3850, 78.4867),
                (17.3850, 78.4872),
                (17.3855, 78.4872),
                (17.3855, 78.4867),
            ]
            drone.create_survey_mission(field_bounds, altitude=30)

            # Execute mission
            drone.arm()
            time.sleep(0.5)
            drone.takeoff(30)

            # Visit waypoints
            total = len(drone.mission_waypoints)
            for i, wp in enumerate(drone.mission_waypoints[:5]):  # Limit to 5 for demo
                mission_data['progress'] = int((i / min(total, 5)) * 100)
                drone.goto(wp.coordinate)
                drone.capture_image()
                time.sleep(0.3)

            mission_data['progress'] = 100
            mission_data['status'] = 'completed'

            # Return home
            drone.return_to_home()

        except Exception as e:
            mission_data['status'] = 'error'
            mission_data['error'] = str(e)

    thread = threading.Thread(target=demo_thread)
    thread.start()

    return jsonify({'success': True, 'status': 'demo_started'})


# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Server error'}), 500


# Initialize on startup
initialize_system()


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("AI-POWERED AGRICULTURAL DRONE SYSTEM")
    print("=" * 60)
    print("\nStarting web dashboard...")
    print("Open http://127.0.0.1:5000 in your browser")
    print("=" * 60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
