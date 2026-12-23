# AeroSim UAV Security Simulation

A Software-in-the-Loop UAV simulation integrating geofencing and LiDAR-based obstacle monitoring using ArduPilot SITL, Gazebo Sim and Python.

## Research Objective

Evaluate how effectively geofencing and LiDAR-based obstacle detection can be integrated into a simulated UAV environment to monitor geographical restrictions and physical obstacles.

## Architecture

- **ArduPilot SITL:** UAV autopilot simulation.
- **Gazebo Sim:** 3D environment, physics and sensors.
- **MAVLink:** Communication between the autopilot and monitoring application.
- **Python:** LiDAR processing, geofence monitoring and telemetry handling.
- **Dashboard:** Visualization of telemetry, detections and alerts.

## Project Structure

```text
aerosim/
├── app/                  # Python application
├── simulation/
│   ├── models/           # Custom UAV models and assets
│   └── worlds/           # Simulation environments
├── data/
│   └── sample_scans/     # Recorded LiDAR data
├── docs/                 # Architecture and setup documentation
├── tests/                # Automated tests
├── requirements.txt
└── README.md

Current Prototype
- ArduPilot SITL integration
- Gazebo Iris UAV model
- 360-degree, 2D GPU LiDAR
- Direct Gazebo Transport to Python LaserScan processing
- Custom simulation world
Setup
See docs/setup.md for environment installation and launch instructions.
Scope
LiDAR is used for obstacle detection and monitoring, not autonomous obstacle avoidance. Geofence monitoring and physical obstacle detection are treated as separate functions.
Development
The project uses feature branches and pull requests.
- main: Stable project version
- dev: Integration branch
- feature/*: Individual development tasks
License and Attribution
This project builds upon ArduPilot and the ArduPilot Gazebo integration. Their respective licenses and upstream attributions must be preserved. See the upstream repositories for details.
