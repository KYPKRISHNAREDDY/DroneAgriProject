/**
 * AI Agricultural Drone Dashboard - Main JavaScript
 */

// Update interval (ms)
const UPDATE_INTERVAL = 1000;

// State
let updateTimer = null;
let missionStartTime = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    updateTime();
    setInterval(updateTime, 1000);
    startStatusUpdates();
    console.log('Dashboard initialized');
});

// Update current time
function updateTime() {
    const now = new Date();
    const timeStr = now.toLocaleTimeString();
    document.getElementById('current-time').textContent = timeStr;
}

// Start periodic status updates
function startStatusUpdates() {
    updateStatus();
    updateTimer = setInterval(updateStatus, UPDATE_INTERVAL);
}

// Fetch and update drone status
async function updateStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();

        if (data.drone) {
            updateDroneDisplay(data.drone);
        }

        updateMissionProgress(data.progress || 0);
        document.getElementById('images-captured').textContent = data.images_captured || 0;

        // Update system status badge
        const statusBadge = document.getElementById('system-status');
        if (data.mission === 'running') {
            statusBadge.textContent = 'Mission Active';
            statusBadge.classList.add('active');
        } else if (data.mission === 'completed') {
            statusBadge.textContent = 'Mission Complete';
            statusBadge.classList.remove('active');
        } else {
            statusBadge.textContent = 'System Ready';
            statusBadge.classList.remove('active');
        }

    } catch (error) {
        console.error('Status update error:', error);
    }
}

// Update drone display elements
function updateDroneDisplay(drone) {
    // State
    const stateEl = document.getElementById('drone-state');
    stateEl.textContent = drone.state.charAt(0).toUpperCase() + drone.state.slice(1);

    // Battery
    const batteryEl = document.getElementById('battery-level');
    batteryEl.textContent = drone.battery_percent + '%';
    if (drone.battery_percent < 20) {
        batteryEl.style.color = '#e74c3c';
    } else if (drone.battery_percent < 50) {
        batteryEl.style.color = '#f39c12';
    } else {
        batteryEl.style.color = '#2ecc71';
    }

    // Altitude
    document.getElementById('altitude').textContent = drone.position.altitude.toFixed(1) + 'm';

    // Speed
    document.getElementById('speed').textContent = drone.speed.toFixed(1) + ' m/s';

    // Position
    document.getElementById('lat').textContent = drone.position.latitude.toFixed(6);
    document.getElementById('lon').textContent = drone.position.longitude.toFixed(6);
    document.getElementById('heading').textContent = drone.heading.toFixed(0) + '\u00B0';

    // Update drone marker animation
    const droneMarker = document.getElementById('drone-marker');
    if (drone.state === 'flying' || drone.state === 'mission') {
        droneMarker.classList.add('flying');
    } else {
        droneMarker.classList.remove('flying');
    }
}

// Update mission progress
function updateMissionProgress(progress) {
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');

    progressFill.style.width = progress + '%';
    progressText.textContent = progress + '%';

    // Update flight time if mission is running
    if (missionStartTime && progress < 100) {
        const elapsed = Math.floor((Date.now() - missionStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('flight-time').textContent =
            `${minutes}:${seconds.toString().padStart(2, '0')}`;
    }
}

// Drone Control Functions
async function armDrone() {
    try {
        const response = await fetch('/api/drone/arm', { method: 'POST' });
        const data = await response.json();
        showNotification(data.success ? 'Drone armed successfully' : 'Failed to arm drone');
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function takeoff() {
    try {
        const response = await fetch('/api/drone/takeoff', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ altitude: 30 })
        });
        const data = await response.json();
        showNotification(data.success ? 'Taking off...' : 'Failed to takeoff');
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function land() {
    try {
        const response = await fetch('/api/drone/land', { method: 'POST' });
        const data = await response.json();
        showNotification(data.success ? 'Landing...' : 'Failed to land');
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function returnHome() {
    try {
        const response = await fetch('/api/drone/return-home', { method: 'POST' });
        const data = await response.json();
        showNotification(data.success ? 'Returning to home...' : 'Failed to return home');
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

// Mission Control Functions
async function createMission() {
    try {
        const response = await fetch('/api/mission/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                altitude: 30,
                overlap: 0.7
            })
        });
        const data = await response.json();

        if (data.success) {
            document.getElementById('waypoint-count').textContent =
                'Waypoints: ' + data.waypoint_count;
            showNotification('Mission created with ' + data.waypoint_count + ' waypoints');
            drawWaypoints(data.waypoints);
        }
    } catch (error) {
        showNotification('Error creating mission: ' + error.message, 'error');
    }
}

async function startMission() {
    try {
        const response = await fetch('/api/mission/start', { method: 'POST' });
        const data = await response.json();

        if (data.success) {
            missionStartTime = Date.now();
            showNotification('Mission started!');
        } else {
            showNotification(data.error || 'Failed to start mission', 'error');
        }
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function abortMission() {
    try {
        const response = await fetch('/api/mission/abort', { method: 'POST' });
        const data = await response.json();
        showNotification(data.success ? 'Mission aborted' : 'Failed to abort');
        missionStartTime = null;
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function runDemo() {
    try {
        showNotification('Starting demo mission...');
        missionStartTime = Date.now();

        const response = await fetch('/api/demo/run', { method: 'POST' });
        const data = await response.json();

        if (data.success) {
            showNotification('Demo mission running!');
            // Poll for completion
            pollDemoCompletion();
        }
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

async function pollDemoCompletion() {
    const checkStatus = async () => {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();

            if (data.mission === 'completed') {
                showNotification('Demo complete! Check analysis results.');
                await loadAnalysisResults();
            } else if (data.mission === 'running') {
                setTimeout(checkStatus, 1000);
            }
        } catch (error) {
            console.error('Poll error:', error);
        }
    };

    checkStatus();
}

// Analysis Functions
async function analyzeImage() {
    try {
        showNotification('Analyzing image...');

        const patterns = ['healthy', 'mixed', 'stressed', 'diseased'];
        const randomPattern = patterns[Math.floor(Math.random() * patterns.length)];

        const response = await fetch('/api/analyze-image', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ pattern: randomPattern })
        });

        const data = await response.json();

        if (data.crop_analysis) {
            updateNDVIDisplay(data.crop_analysis);
            updateHealthDisplay(data.crop_analysis);
            updateRecommendations(data.crop_analysis.recommendations);
        }

        if (data.ai_detections) {
            updateDetectionResults(data.ai_detections);
        }

        showNotification('Analysis complete!');

    } catch (error) {
        showNotification('Error analyzing: ' + error.message, 'error');
    }
}

async function loadAnalysisResults() {
    try {
        const response = await fetch('/api/analysis/results');
        const data = await response.json();

        if (data.results && data.results.length > 0) {
            const latest = data.results[data.results.length - 1];

            if (latest.analysis) {
                updateNDVIDisplay(latest.analysis);
                updateHealthDisplay(latest.analysis);
                updateRecommendations(latest.analysis.recommendations);
            }

            if (latest.ai_detection) {
                updateDetectionResults(latest.ai_detection);
            }
        }
    } catch (error) {
        console.error('Error loading results:', error);
    }
}

// Update NDVI display
function updateNDVIDisplay(analysis) {
    const ndviValue = document.getElementById('ndvi-value');
    ndviValue.textContent = analysis.ndvi_mean.toFixed(2);

    // Update gauge color based on NDVI
    const gauge = document.getElementById('ndvi-gauge');
    let color;
    if (analysis.ndvi_mean >= 0.6) {
        color = '#27ae60';
    } else if (analysis.ndvi_mean >= 0.4) {
        color = '#2ecc71';
    } else if (analysis.ndvi_mean >= 0.3) {
        color = '#f1c40f';
    } else if (analysis.ndvi_mean >= 0.2) {
        color = '#f39c12';
    } else {
        color = '#e74c3c';
    }

    ndviValue.style.color = color;
}

// Update health display
function updateHealthDisplay(analysis) {
    const healthIndicator = document.querySelector('.health-indicator');
    const healthText = document.querySelector('.health-text');
    const healthPercent = document.getElementById('health-percent');

    // Remove all classes
    healthIndicator.classList.remove('excellent', 'good', 'moderate', 'poor', 'critical');

    // Add appropriate class
    healthIndicator.classList.add(analysis.health_status);
    healthText.textContent = analysis.health_status.charAt(0).toUpperCase() +
                             analysis.health_status.slice(1);
    healthPercent.textContent = analysis.health_percentage.toFixed(1) + '%';
}

// Update detection results
function updateDetectionResults(detections) {
    const container = document.getElementById('detection-results');
    container.innerHTML = '';

    if (!detections || detections.length === 0) {
        container.innerHTML = '<p class="no-data">No issues detected</p>';
        return;
    }

    detections.forEach(detection => {
        const item = document.createElement('div');
        item.className = 'detection-item';
        item.innerHTML = `
            <span class="disease-name">${formatDiseaseName(detection.disease_type)}</span>
            <br>
            <span class="confidence">Confidence: ${(detection.confidence * 100).toFixed(0)}% |
            Severity: ${detection.severity}</span>
        `;
        container.appendChild(item);
    });
}

// Update recommendations
function updateRecommendations(recommendations) {
    const list = document.getElementById('recommendations');
    list.innerHTML = '';

    if (!recommendations || recommendations.length === 0) {
        list.innerHTML = '<li>No recommendations available</li>';
        return;
    }

    recommendations.slice(0, 5).forEach(rec => {
        const li = document.createElement('li');
        li.textContent = rec;
        list.appendChild(li);
    });
}

// Helper function to format disease names
function formatDiseaseName(name) {
    return name.split('_').map(word =>
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

// Draw waypoints on map
function drawWaypoints(waypoints) {
    const container = document.getElementById('waypoints');
    container.innerHTML = '';

    // Calculate bounds
    if (!waypoints || waypoints.length === 0) return;

    const mapGrid = document.querySelector('.map-grid');
    const width = mapGrid.offsetWidth;
    const height = mapGrid.offsetHeight;

    waypoints.forEach((wp, index) => {
        const marker = document.createElement('div');
        marker.className = 'waypoint-marker';
        marker.style.cssText = `
            position: absolute;
            width: 10px;
            height: 10px;
            background: #3498db;
            border-radius: 50%;
            left: ${10 + (index % 5) * 15}%;
            top: ${10 + Math.floor(index / 5) * 15}%;
        `;
        container.appendChild(marker);
    });
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 25px;
        background: ${type === 'error' ? '#e74c3c' : '#2ecc71'};
        color: white;
        border-radius: 8px;
        z-index: 9999;
        animation: slideIn 0.3s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Modal functions
function openModal() {
    document.getElementById('log-modal').classList.add('active');
}

function closeModal() {
    document.getElementById('log-modal').classList.remove('active');
}

// Add CSS for animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    .waypoint-marker {
        box-shadow: 0 0 5px #3498db;
    }
`;
document.head.appendChild(style);

// Log message
console.log('AI Agricultural Drone Dashboard loaded');
