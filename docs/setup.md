# AeroSim Development Setup

## Reference Environment

The initial development environment:

- OS: Ubuntu 26.04.1 LTS (WSL2)
- Architecture: x86_64
- Gazebo Sim: Jetty (10.7.0)
- ArduPilot: SITL
- Python: 3.14.4

Other operating systems may require adjusted installation instructions.

## 1. Install Dependencies

Install the required ArduPilot, Gazebo Sim and Python dependencies.

ArduPilot:
https://ardupilot.org/dev/docs/building-setup-linux.html

Gazebo:
https://gazebosim.org/docs

ArduPilot Gazebo integration:
https://github.com/ArduPilot/ardupilot_gazebo

## 2. Clone External Dependencies

Keep external dependencies separate from the AeroSim repository.

```bash
mkdir -p ~/aerosim/dependencies
cd ~/aerosim/dependencies

git clone https://github.com/ArduPilot/ardupilot.git
git clone https://github.com/ArduPilot/ardupilot_gazebo.git
Configure Gazebo Resources
Add the AeroSim model and upstream model directories to Gazebo's resource path.
export GZ_SIM_RESOURCE_PATH="$HOME/aerosim/repo/simulation/models:$HOME/aerosim/dependencies/ardupilot_gazebo/models:$HOME/aerosim/repo/simulation/worlds:$GZ_SIM_RESOURCE_PATH"


Configure the plugin path according to the upstream build location.
4. Python Environment
Create a separate application environment:
cd ~/aerosim/repo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt


Gazebo Transport Python bindings must be installed and compatible with the installed Gazebo version.
5. Launch Gazebo
gz sim -v4 -r simulation/worlds/aerosim_test.sdf


6. Launch ArduPilot SITL
In a separate terminal, activate the ArduPilot environment and run:
cd ~/aerosim/dependencies/ardupilot
sim_vehicle.py -v ArduCopter -f gazebo-iris --model JSON --map --console


7. Run the LiDAR Processor
In another terminal:
cd ~/aerosim/repo
source .venv/bin/activate
python app/lidar_processor.py


Expected output includes the nearest obstacle distance, direction and number of valid LiDAR returns.
Notes
- Launch Gazebo before SITL.
- Use only one SITL instance at a time.
- Do not use flight-control commands during initial sensor integration tests.
- LiDAR processing subscribes directly to Gazebo Transport.
- The reference environment is under active development; verify dependency versions before reproducing experiments.
  EOF

