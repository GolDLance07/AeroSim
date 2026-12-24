# AeroSim LiDAR Validation

**Experiment date:** 23 December 2026  
**Status:** Initial validation completed

## 1. Objective

Validate that the Gazebo-based 360-degree LiDAR sensor:

- Publishes obstacle measurements correctly.
- Can be accessed through Python using Gazebo Transport.
- Reports obstacle directions consistent with the simulated world.
- Produces distances consistent with known obstacle geometry.
- Continues publishing measurements while the UAV is moving.

## 2. Experimental configuration

| Parameter | Configuration |
|---|---|
| Simulator | Gazebo Jetty |
| Gazebo version | 10.7.0 |
| Autopilot | ArduPilot SITL |
| UAV model | Custom Iris with LiDAR |
| LiDAR type | GPU LiDAR |
| LiDAR topic | `/aerosim/lidar/scan` |
| Horizontal samples | 360 |
| Field of view | 360 degrees |
| Update rate | 10 Hz |
| Minimum range | 0.2 m |
| Maximum range | 20 m |
| Range resolution | 0.01 m |
| Python interface | Gazebo Transport |
| Message type | `LaserScan` |

## 3. Sensor integration

The LiDAR sensor is embedded directly inside the UAV's existing `base_link`.

The Python application subscribes to the Gazebo Transport topic:

`/aerosim/lidar/scan`

The application extracts finite range readings, calculates their corresponding angles, and identifies nearby obstacles.

The LiDAR data is received directly from Gazebo. It does not pass through MAVProxy or MAVLink.

## 4. Test 1 — Sensor publishing and Python subscription

**Objective:** Verify that the sensor publishes usable range measurements and that Python can receive them.

Observed output:

```text
Beams: 360 | Valid: 72 | Nearest: 8.00 m
Loading older messages…
im back lets continue

Welcome back. 😂 Let's pick up exactly where we stopped.

Our next objective is to finish the LiDAR validation phase and preserve the experimental evidence before moving into geofencing.

We'll do this in order:

    Record the static obstacle measurements.

    Repeat the measurement to check consistency.

    Test another obstacle position.

    Close out the validation phase and begin geofencing.

No more unnecessary flight experiments. We already have a working UAV–Gazebo–LiDAR–Python pipeline.
Step 1 — Check the repository

Run this in WSL:

cd ~/aerosim/repo && git status --short && find docs -maxdepth 2 -type f -print

Send me the output. We'll preserve the results in the existing documentation structure without disturbing your verified baseline.
/mnt/c/Users/Aarush$ cd ~/aerosim/repo && git status --short && find docs -maxdepth 2 -type f -print
 M app/lidar_angles.py
docs/setup.md

Good. The working tree shows exactly one modification: app/lidar_angles.py. That's our focused diagnostic update from yesterday.

We also have docs/setup.md, but no experiment record yet.

Let's create a dedicated experiment log rather than mixing research results into setup instructions.
Step 2 — Create the experiment record

Run:

cd ~/aerosim/repo && mkdir -p docs/experiments && touch docs/experiments/lidar-validation.md

This creates a separate place for:

    Experimental setup

    World obstacle geometry

    LiDAR configuration

    Theoretical vs measured distances

    Measurement error

    Test limitations

Once that's done, tell me. We'll populate it with the results we've already verified.
done

Excellent. Now let's populate the experiment record with the results we've actually observed.

Run this command to write the complete document:

cd ~/aerosim/repo && cat > docs/experiments/lidar-validation.md <<'EOF'
# AeroSim LiDAR Validation

**Experiment date:** 23 December 2026  
**Status:** Initial validation completed

## 1. Objective

Validate that the Gazebo-based 360-degree LiDAR sensor:

- Publishes obstacle measurements correctly.
- Can be accessed through Python using Gazebo Transport.
- Reports obstacle directions consistent with the simulated world.
- Produces distances consistent with known obstacle geometry.
- Continues publishing measurements while the UAV is moving.

## 2. Experimental configuration

| Parameter | Configuration |
|---|---|
| Simulator | Gazebo Jetty |
| Gazebo version | 10.7.0 |
| Autopilot | ArduPilot SITL |
| UAV model | Custom Iris with LiDAR |
| LiDAR type | GPU LiDAR |
| LiDAR topic | `/aerosim/lidar/scan` |
| Horizontal samples | 360 |
| Field of view | 360 degrees |
| Update rate | 10 Hz |
| Minimum range | 0.2 m |
| Maximum range | 20 m |
| Range resolution | 0.01 m |
| Python interface | Gazebo Transport |
| Message type | `LaserScan` |

## 3. Sensor integration

The LiDAR sensor is embedded directly inside the UAV's existing `base_link`.

The Python application subscribes to the Gazebo Transport topic:

`/aerosim/lidar/scan`

The application extracts finite range readings, calculates their corresponding angles, and identifies nearby obstacles.

The LiDAR data is received directly from Gazebo. It does not pass through MAVProxy or MAVLink.

## 4. Test 1 — Sensor publishing and Python subscription

**Objective:** Verify that the sensor publishes usable range measurements and that Python can receive them.

Observed output:

```text
Beams: 360 | Valid: 72 | Nearest: 8.00 m

Results:

    360 angular measurements were present in each scan.

    72 readings returned finite obstacle distances in the observed configuration.

    Remaining readings had no valid obstacle return within the sensor's range.

Result: Passed.
5. Test 2 — Controlled UAV flight

Objective: Verify LiDAR operation during controlled UAV flight.

Procedure:

    Launch Gazebo and ArduPilot SITL.

    Arm the UAV.

    Execute a controlled takeoff to approximately 2 metres.

    Observe LiDAR output while hovering.

    Land using ArduPilot's LAND mode.

Observed LiDAR output:
Beams: 360 | Valid: 72 | Nearest: 7.99 m

The UAV maintained a stable hover and completed a controlled landing.

Result: Passed for the tested flight.
6. Test 3 — LiDAR response during movement

Objective: Verify that obstacle readings change when the UAV moves.

The UAV was commanded to move using the MAVProxy velocity command:
velocity 0.5 0 0

Observed readings changed from the stationary baseline:
Rear: 14.65 m (9 returns)
Right: 8.00 m (63 returns)
Total: 72/360

To:
Rear: approximately 15.83–15.85 m
Right: approximately 8.00–8.01 m
Total: 69/360

The UAV was subsequently stopped and landed.

Result: Passed as a qualitative movement-response test.

Note: This test establishes that readings changed during movement. It does not independently establish measurement accuracy throughout the flight path.
7. Test 4 — Static obstacle distance and angular validation

Objective: Compare LiDAR measurements against known obstacle geometry.
7.1 Building 1

World configuration:

    Centre: (12, 0, 5)

    Dimensions: 8 × 8 × 10 m

    Nearest X face: X = 8 m

    UAV spawn position: (0, 0)

    UAV Gazebo spawn yaw: 90 degrees

Observed LiDAR return:
Angle: approximately -90.75 degrees
Distance: approximately 8.00 m

The observed distance agrees with the expected 8 m distance to the building's nearest face.
7.2 Obstacle wall

World configuration:

    Centre: (15, -12, 1.5)

    Dimensions: 12 × 1 × 3 m

    Horizontal X bounds: 9 to 21 m

    Horizontal Y bounds: -12.5 to -11.5 m

    UAV spawn position: (0, 0)

    UAV Gazebo spawn yaw: 90 degrees

The wall's nearest horizontal corner is (9, -11.5).

The corresponding continuous world bearing is approximately -51.95 degrees.

The measured LiDAR beam was:
LiDAR-local angle: -141.894 degrees
Measured distance: 14.649 m

Assuming the LiDAR horizontal orientation follows the UAV's 90-degree Gazebo spawn yaw, the corresponding world bearing is approximately -51.894 degrees.

For this beam, the ray intersects the wall's near edge at Y = -11.5 m.

The theoretical intersection distance is calculated as:
d = 11.5 / abs(sin(-51.894 degrees))

Approximate theoretical distance:
14.615 m

Comparison:

Measurement
	

Value

Theoretical ray intersection
	

14.615 m

Measured LiDAR distance
	

14.649 m

Absolute difference
	

0.034 m

Relative difference
	

Approximately 0.23%

Observed neighbouring returns:

LiDAR angle
	

Measured distance

-143.900 degrees
	

15.312 m

-142.897 degrees
	

14.902 m

-141.894 degrees
	

14.649 m

-140.891 degrees
	

14.875 m

-139.889 degrees
	

14.989 m

-138.886 degrees
	

15.222 m

-137.883 degrees
	

15.460 m

Result: Strong agreement between the measured return and the calculated ray intersection for this static configuration.
8. Current findings

The experiments demonstrate:

    Gazebo publishes 360-degree LiDAR scans.

    Python successfully subscribes to and processes the scans.

    The sensor operates during controlled UAV flight.

    LiDAR readings respond to UAV movement.

    Static obstacle distances and angular measurements agree with the known simulated geometry in the tested configuration.

9. Limitations

These results are preliminary and apply to the tested simulation configuration.

The following work remains:

    Repeat measurements to assess consistency.

    Test additional obstacle positions and orientations.

    Evaluate measurements from different UAV positions and heights.

    Quantify measurement error across multiple trials.

    Evaluate performance under different simulation conditions.

The current implementation performs obstacle detection and measurement. It does not implement autonomous obstacle avoidance.
10. Conclusion

The initial experiments establish a working integration between the Gazebo environment, the custom UAV model, the simulated LiDAR sensor, and the Python processing application.

The static obstacle experiment produced a measured distance of 14.649 m against a calculated ray intersection of approximately 14.615 m.

This provides an initial experimental baseline for subsequent development of the AeroSim UAV security framework, including geofence monitoring and integrated telemetry analysis.

## 11. Test 5 — Static LiDAR repeatability

**Experiment date:** 24 December 2026

**Objective:** Evaluate the consistency of consecutive LiDAR measurements while the UAV and simulated environment remain stationary.

### Procedure

1. Started the Gazebo test world without ArduPilot SITL.
2. Kept the UAV and environment stationary.
3. Subscribed to `/aerosim/lidar/scan` using the Python repeatability collector.
4. Collected 10 consecutive scans.
5. Calculated the mean, minimum, maximum and population standard deviation of the nearest-obstacle distances.

### Results

| Metric | Result |
|---|---:|
| Scans collected | 10 |
| Mean nearest distance | 8.0005 m |
| Minimum nearest distance | 8.0005 m |
| Maximum nearest distance | 8.0005 m |
| Population standard deviation | 0.0000 m |
| Mean valid returns | 72/360 |

All ten scans reported:

- Nearest obstacle distance: 8.000 m (rounded to three decimal places).
- Valid obstacle returns: 72/360.

### Interpretation

No measurable variation was observed in the nearest-obstacle distance across the ten consecutive scans at the reported precision.

This demonstrates repeatability under the tested stationary Gazebo configuration.

### Limitations

- The experiment used a stationary simulated UAV and static environment.
- The results do not establish real-world sensor accuracy.
- Ten consecutive scans are a preliminary repeatability test, not a comprehensive statistical reliability assessment.
- Additional tests involving different obstacle positions, UAV positions and simulation conditions are required.

**Result:** Passed — stationary scan repeatability demonstrated.

## Test 6: Obstacle Position Sensitivity

**Date:** 24 December 2026
**Objective:** Evaluate whether LiDAR distance measurements respond consistently when a static obstacle is repositioned in Gazebo.

### Experimental Configuration

- Drone spawn position: (0, 0, 0.195)
- Drone yaw: 90°
- LiDAR: 360 horizontal beams, 10 Hz, 0.2–20 m range
- Building 1 dimensions: 8 × 8 × 10 m
- Original building position: (12, 0, 5)
- Modified building position: (16, 0, 5)
- Other world elements remained unchanged.

### Expected Geometric Change

The nearest face of Building 1 initially occupied X = 8 m. After moving its centre from X = 12 m to X = 16 m, the nearest face moved to X = 12 m.

The expected LiDAR distance in the corresponding direction therefore increased by approximately 4 m.

### Observed Results

| Measurement | Original | Modified |
|---|---:|---:|
| Building centre X | 12 m | 16 m |
| Nearest face X | 8 m | 12 m |
| Right-sector nearest return | 8.00 m | 12.00 m |
| Right-sector valid returns | 63 | 46 |
| Rear-sector nearest return | 14.65 m | 14.65 m |

The modified configuration consistently produced a Right-sector nearest return of 12.00 m across the observed output samples.

### Interpretation

The measured Right-sector distance increased by 4.00 m, matching the expected displacement of the building's nearest face.

The unchanged Rear-sector measurement provides an additional indication that the observed change was associated with the repositioned building rather than a general change in LiDAR readings.

The reduction in valid returns from 63 to 46 is consistent with the changed obstacle geometry and angular coverage.

### Limitations

- The experiment used a static Gazebo environment.
- The result validates one controlled obstacle displacement and sensor orientation.
- It does not establish real-world LiDAR accuracy or performance under dynamic conditions.
- The experiment evaluates obstacle detection, not autonomous obstacle avoidance.

### Conclusion

The experiment demonstrates that the LiDAR processing pipeline responds consistently to a controlled change in obstacle position. The observed distance change agrees with the expected geometric displacement, providing further validation of the simulated obstacle-detection pipeline.
