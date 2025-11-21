# AI-Powered Drone for Precision Agriculture

## Crop Monitoring and Plant Health Tracking System

---

## Project Overview

This project implements an **AI-powered drone system for precision agriculture** that performs:
- **Crop Monitoring**: Automated field surveys using drone simulation
- **NDVI Analysis**: Vegetation health assessment using spectral analysis
- **AI Disease Detection**: Machine learning-based plant disease identification
- **Actionable Recommendations**: Data-driven agricultural management suggestions

---

## Table of Contents

1. [Team Details](#team-details)
2. [Problem Statement](#problem-statement)
3. [Design Overview](#design-overview)
4. [Tools & Technologies](#tools--technologies)
5. [System Architecture](#system-architecture)
6. [Installation Guide](#installation-guide)
7. [Execution Instructions](#execution-instructions)
8. [Features](#features)
9. [Screenshots & Demo](#screenshots--demo)
10. [Team Contribution](#team-contribution)
11. [Future Enhancements](#future-enhancements)

---

## Team Details

| Roll No. | Name | Email |
|----------|------|-------|
| [Roll No. 1] | [Name 1] | [email1@example.com] |
| [Roll No. 2] | [Name 2] | [email2@example.com] |
| [Roll No. 3] | [Name 3] | [email3@example.com] |

**Question No.:** [Your Question Number]

---

## Problem Statement

### Challenge
Traditional farming methods lack real-time monitoring capabilities, leading to:
- Delayed detection of crop diseases
- Inefficient water and fertilizer usage
- Significant crop losses (up to 40% globally)
- Manual inspection is time-consuming and labor-intensive

### Solution
An AI-powered drone system that:
1. Autonomously surveys agricultural fields
2. Captures multispectral imagery for health analysis
3. Uses AI to detect diseases and deficiencies
4. Provides actionable recommendations to farmers

---

## Design Overview

### System Flow

```
[Drone Initialization]
        |
        v
[Mission Planning] --> [Field Boundary Definition]
        |
        v
[Autonomous Flight] --> [Image Capture at Waypoints]
        |
        v
[Image Processing] --> [NDVI Calculation]
        |
        v
[AI Analysis] --> [Disease Detection]
        |
        v
[Report Generation] --> [Recommendations]
        |
        v
[Dashboard Display] --> [Farmer Action]
```

### Key Components

1. **Drone Simulator Module** (`src/drone_simulator.py`)
   - GPS navigation simulation
   - Waypoint mission planning
   - Battery and flight status management
   - Image capture simulation

2. **Crop Monitoring Module** (`src/crop_monitor.py`)
   - NDVI (Normalized Difference Vegetation Index) calculation
   - Health status classification
   - Stress area identification
   - Trend analysis

3. **AI Plant Health Module** (`src/ai_plant_health.py`)
   - Disease detection using ML simulation
   - 9-class classification (8 diseases + healthy)
   - Severity assessment
   - Treatment recommendations

4. **Web Dashboard** (`app.py`, `templates/`, `static/`)
   - Real-time drone status monitoring
   - Mission control interface
   - Analysis visualization
   - Report generation

---

## Tools & Technologies

### Programming Language
- **Python 3.8+** - Primary development language

### Frameworks & Libraries

| Library | Purpose | Version |
|---------|---------|---------|
| Flask | Web framework for dashboard | 2.0+ |
| NumPy | Numerical computations | 1.21+ |
| OpenCV | Image processing | 4.5+ |
| TensorFlow | AI/ML framework | 2.8+ |
| Matplotlib | Data visualization | 3.4+ |
| DroneKit | Drone simulation | 2.9+ |

### Simulation Tools
- **DroneKit-SITL** - Software-In-The-Loop drone simulator
- **Custom Python Simulator** - Lightweight drone simulation (no external dependencies)

### Development Environment
- **Platform**: Windows/Linux/macOS
- **IDE**: VS Code / PyCharm (recommended)
- **Browser**: Chrome/Firefox (for dashboard)

---

## System Architecture

```
DroneAgriProject/
|
|-- app.py                  # Flask web application
|-- main.py                 # Command-line demo entry point
|-- requirements.txt        # Python dependencies
|-- README.md               # This documentation
|
|-- src/
|   |-- __init__.py
|   |-- drone_simulator.py  # Drone flight simulation
|   |-- crop_monitor.py     # NDVI analysis module
|   |-- ai_plant_health.py  # AI disease detection
|
|-- templates/
|   |-- index.html          # Dashboard HTML template
|
|-- static/
|   |-- css/
|   |   |-- style.css       # Dashboard styling
|   |-- js/
|   |   |-- main.js         # Dashboard JavaScript
|   |-- images/             # Static images
|
|-- data/                   # Data storage
|-- models/                 # AI model files (if any)
|-- tests/                  # Unit tests
|-- sample_images/          # Sample crop images
```

---

## Installation Guide

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Web browser (Chrome/Firefox recommended)

### Step-by-Step Installation

#### 1. Clone the Repository
```bash
git clone https://github.com/KYPKRISHNAREDDY/DroneAgriProject.git
cd DroneAgriProject
```

#### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Verify Installation
```bash
python -c "import numpy; import flask; print('Installation successful!')"
```

---

## Execution Instructions

### Option 1: Command-Line Demo (Recommended for Quick Testing)

```bash
# Full demonstration (5-10 minutes)
python main.py

# Quick demo (1 minute)
python main.py --quick
```

### Option 2: Web Dashboard

```bash
# Start the web server
python app.py

# Open in browser
# Navigate to: http://127.0.0.1:5000
```

### Option 3: Individual Module Testing

```bash
# Test drone simulator
python src/drone_simulator.py

# Test crop monitoring
python src/crop_monitor.py

# Test AI detection
python src/ai_plant_health.py
```

---

## Features

### 1. Drone Simulation
- Realistic GPS navigation
- Automatic waypoint generation
- Battery management
- Return-to-home safety feature

### 2. NDVI Analysis
- Normalized Difference Vegetation Index calculation
- 5-level health classification:
  - Excellent (NDVI > 0.6)
  - Good (0.4-0.6)
  - Moderate (0.3-0.4)
  - Poor (0.2-0.3)
  - Critical (< 0.2)

### 3. AI Disease Detection
Detects 8 types of crop issues:
- Bacterial Blight
- Leaf Rust
- Powdery Mildew
- Leaf Spot
- Nitrogen Deficiency
- Phosphorus Deficiency
- Water Stress
- Pest Damage

### 4. Web Dashboard Features
- Real-time drone status monitoring
- Mission planning and execution
- Interactive progress tracking
- Analysis result visualization
- Recommendation display

---

## Screenshots & Demo

### Web Dashboard
```
+----------------------------------------------------------+
|  AI Agricultural Drone System                    Ready   |
+----------------------------------------------------------+
|  DRONE CONTROL    |   MISSION CONTROL   |   CROP ANALYSIS|
|                   |                     |                |
|  State: Idle      |   [Create Mission]  |   NDVI: 0.65   |
|  Battery: 100%    |   [Start Mission]   |   Health: Good |
|  Altitude: 0m     |   [Abort]           |   85% Healthy  |
|  Speed: 0 m/s     |                     |                |
|                   |   Progress: [====]  |   AI Detection |
|  [ARM] [TAKEOFF]  |   75%               |   - Healthy    |
|  [LAND] [RTH]     |                     |   - No issues  |
+----------------------------------------------------------+
```

### Command Line Output
```
============================================================
  AI-POWERED DRONE FOR PRECISION AGRICULTURE
============================================================

PHASE 1: DRONE INITIALIZATION
Home Position: 17.3850, 78.4867
Drone Status: idle
Battery Level: 100%

PHASE 2: MISSION PLANNING
Mission created with 12 waypoints
Estimated coverage: ~0.5 hectares

PHASE 3: FLIGHT EXECUTION
[Executing survey mission]
Image captured: IMG_1234_5678
Battery: 92.5%

PHASE 4: CROP HEALTH ANALYSIS
Zone A - NDVI: 0.653, Status: GOOD
Zone B - NDVI: 0.421, Status: MODERATE
Overall Health: 78.5%

PHASE 5: AI DISEASE DETECTION
Detection: Nitrogen Deficiency
Confidence: 72%
Severity: mild

PHASE 6: RECOMMENDATIONS
1. Apply nitrogen fertilizer
2. Monitor growth weekly
3. Check irrigation system
```

---

## Team Contribution

| Team Member | Contribution | Percentage |
|-------------|--------------|------------|
| [Name 1] | Drone simulation module, Flight control logic | 25% |
| [Name 2] | NDVI analysis, Crop monitoring algorithms | 25% |
| [Name 3] | AI disease detection, ML model simulation | 25% |
| [Name 4] | Web dashboard, Integration, Documentation | 25% |

### Detailed Contributions:

**Member 1 - Drone System**
- Implemented drone simulator class
- GPS navigation algorithms
- Mission planning logic
- Battery management system

**Member 2 - Crop Analysis**
- NDVI calculation algorithms
- Health classification system
- Stress area detection
- Trend analysis

**Member 3 - AI Module**
- Disease detection framework
- Multi-class classification simulation
- Severity assessment
- Treatment recommendation engine

**Member 4 - Dashboard & Integration**
- Flask web application
- Frontend design (HTML/CSS/JS)
- API endpoints
- System integration and testing

---

## Future Enhancements

1. **Hardware Integration**
   - Connect to real drones (DJI, Pixhawk)
   - Actual multispectral camera support

2. **Advanced AI**
   - Train on real crop disease datasets
   - Implement transfer learning with ResNet/EfficientNet
   - Real-time edge computing on drone

3. **Cloud Integration**
   - Cloud-based data storage
   - Multi-farm management
   - Historical data analytics

4. **Mobile Application**
   - Android/iOS app for farmers
   - Push notifications for alerts
   - Offline capability

---

## References

1. NDVI Documentation - NASA Earth Observatory
2. DroneKit Documentation - https://dronekit.io/
3. Plant Disease Detection using Deep Learning - IEEE
4. Precision Agriculture Guidelines - FAO

---

## License

This project is developed for educational purposes.

---

## Contact

For questions or issues, contact the team members listed above.

---

**Submission Date**: 14.12.2025
**Live Demo**: On or before 12.12.2025
**Google Classroom Code**: kztl4rbm
