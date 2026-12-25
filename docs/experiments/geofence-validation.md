# Geofence Validation Experiment

## 1. Objective

Evaluate the implementation and integration of geographical boundary monitoring within the AeroSim Software-in-the-Loop (SITL) UAV simulation.

The experiment evaluates:
- GPS telemetry acquisition through MAVLink.
- Distance calculation relative to the UAV home position.
- Geofence state classification.
- GPS telemetry validation.
- Warning and breach event logging.
- Comparison with native ArduPilot geofence behaviour.
- Guided velocity avoidance near the configured geofence boundary.

The objective is to validate the software monitoring implementation and investigate how it interacts with native ArduPilot geofence and avoidance mechanisms.

## 2. Experimental Environment

| Component | Configuration |
|---|---|
| Autopilot | ArduPilot SITL |
| Simulator | Gazebo Sim 10 |
| Telemetry protocol | MAVLink |
| Python interface | pymavlink |
| Geofence monitor | Custom Python implementation |
| Geofence geometry | Circular |
| Geofence radius | 40 m |
| Python warning threshold | 35 m |
| Monitoring interval | 0.2 seconds |
| GPS minimum fix | 3D fix (fix type 3) |

The test environment used a dedicated Gazebo world:

`simulation/worlds/aerosim_geofence_test.sdf`

The world retained the UAV model and required simulation plugins while removing obstacle models to isolate geofence testing.

## 3. Coordinate System

The Gazebo world uses East-North-Up (ENU) coordinates, while ArduPilot uses North-East-Down (NED).

The model-specific Gazebo-to-NED transformation was inspected to establish the coordinate relationship:

- Gazebo +X corresponds to East.
- Gazebo -X corresponds to West.
- Gazebo +Y corresponds to North.
- Gazebo -Y corresponds to South.

The Gazebo world spherical coordinates were configured as:

- Latitude: -35.363262
- Longitude: 149.165237
- Elevation: 584 m
- Heading: 0 degrees

ArduPilot's reported home position was approximately:

- Latitude: -35.3632621
- Longitude: 149.1652374

## 4. Python Geofence Implementation

The Python geofence monitor consists of the following modules:

| Module | Responsibility |
|---|---|
| config.py | Geofence and telemetry configuration |
| monitor.py | Distance calculation and state classification |
| telemetry.py | MAVLink connection and GPS acquisition |
| logger.py | Geofence event logging |
| main.py | Continuous monitoring runtime |

### 4.1 Distance Calculation

The monitor uses the Haversine formula to calculate great-circle distance between the configured home position and the current GPS position.

The calculated distance is expressed in metres.

### 4.2 State Classification

The configured geofence radius is 40 metres, with a 5-metre warning zone.

| Distance from home | Python state |
|---|---|
| Below 35 m | INSIDE |
| 35 m to below 40 m | APPROACHING |
| 40 m or greater | BREACH |

The monitor validates GPS fix availability and position freshness before evaluating the current position.

The classification thresholds are inclusive at their respective upper boundaries:

- 35 m enters APPROACHING.
- 40 m enters BREACH.

### 4.3 Telemetry Validation

The telemetry component obtains GPS information through MAVLink.

The implementation validates:

- Availability of a MAVLink heartbeat.
- Availability of GPS position data.
- Minimum GPS fix quality.
- Freshness of received position data.
- Availability of the home position.

Invalid or stale position data is rejected rather than being treated as a valid geofence observation.

### 4.4 Event Logging

State transitions are recorded in JSON Lines format at:

`logs/geofence_events.jsonl`

Each event contains:

- UTC timestamp.
- Geofence state.
- Distance from home.
- Latitude.
- Longitude.

Repeated readings in the same state are not logged as new transition events.

The logger supports appending multiple events to the same JSONL file.

## 5. Unit Testing

The geofence calculation, classification, telemetry acquisition and event logging components were tested using Python's unittest framework.

The test suite covers:

### Geofence calculation and classification

1. Identical home and current coordinates.
2. Position inside the boundary.
3. Position in the approaching zone.
4. Position outside the boundary.
5. Complete position evaluation.
6. Exactly 35 m warning threshold.
7. Position just below 35 m.
8. Exactly 40 m breach threshold.
9. Position just below 40 m.
10. Position just above 40 m.

### GPS telemetry

11. Connection cleanup after use.
12. Cleanup when no connection exists.
13. Rejection of a missing heartbeat.
14. Rejection of insufficient GPS fix quality.
15. Rejection of missing position data.
16. Rejection of stale position data.
17. Successful retrieval of valid GPS data.
18. Correct home position conversion.
19. Rejection of a missing home position message.

### Event logging

20. Appending multiple events.
21. Writing events in JSONL format.

**Result: 21/21 tests passed.**

Additional validation:
- Python compilation completed successfully.
- `git diff --check` completed without errors.

Commands used:

```bash
python -m unittest tests.test_geofence tests.test_geofence_telemetry -v
python -m compileall -q app/geofence tests
git diff --check
6. Live Telemetry Validation
The Python monitor successfully connected to ArduPilot SITL through MAVLink.

The monitor obtained the home position and received valid GPS telemetry.

Observed monitoring states included:
Observed distance	Python state
0.00 m	INSIDE
30.07 m	INSIDE
34.27 m	INSIDE
35.09 m	APPROACHING
35.27 m	APPROACHING
37.07 m	APPROACHING
39.10 m	APPROACHING
39.14 m	APPROACHING
These observations demonstrate that the Python monitor received live telemetry and updated its state as the simulated UAV moved relative to home.

The monitor also recorded state transitions in its JSONL event log.
6.1 Controlled Approach Experiment
A separate controlled velocity experiment was performed to evaluate the Python geofence monitor during UAV movement.

The experiment used a commanded northward velocity of 0.5 m/s and a stopping target of approximately 30 m.

The observed distance increased from approximately 0 m to 30 m.

The experiment terminated after reaching the configured approach target.

This provided a controlled baseline for observing the UAV's movement and the corresponding GPS-based distance measurements.
7. Native ArduPilot Geofence Comparison
The native ArduPilot circular fence was configured with:
Parameter	Value
FENCE_ENABLE	1
FENCE_TYPE	2
FENCE_RADIUS	40 m
FENCE_ACTION	0 (Report Only)
FENCE_MARGIN	2 m
FENCE_MARGIN_XY	0 m
FENCE_OPTIONS	0
The native ArduPilot geofence and the custom Python monitor operate as separate mechanisms.

The Python monitor calculates and classifies GPS-based distance, while native ArduPilot code performs its own fence validation, monitoring and avoidance processing.
7.1 Guided Destination Validation
ArduPilot's Guided destination validation checks whether a proposed destination lies within the configured circular fence.

Source-code inspection identified the destination validation path in Guided mode.

The inspected implementation rejects a proposed destination when its distance from home is greater than the configured circle radius.

Test attempts to command destinations beyond the configured boundary were rejected.

DataFlash error records from the earlier experiment identified the navigation destination-outside-fence error.

This demonstrates rejection of invalid Guided destinations before the UAV reaches those positions.

It is distinct from an actual in-flight fence breach.
7.2 Native In-Flight Monitoring
The inspected native circular fence monitoring code uses a greater-than-or-equal comparison for in-flight breach detection.

The configured 2 m margin produces a native horizontal margin threshold of approximately 38 m.

The relationship is:
\[
R_{\mathrm{margin}} = R_{\mathrm{fence}} - M_{\mathrm{fence}}
\]

\[
R_{\mathrm{margin}} = 40 - 2 = 38\text{ m}
\]

The Python monitor uses a separate 35 m warning threshold. Therefore, the two warning thresholds are intentionally not identical.

Native FENCE_STATUS reports actual breach information. Margin warnings are handled separately.
7.3 Important Experimental Limitation
An actual native in-flight boundary crossing was not successfully demonstrated in this experiment.

The Guided destination attempts were rejected before the UAV reached the proposed outside positions.

Consequently:
- Guided destination rejection was observed.
- Python live monitoring was observed.
- Native in-flight breach behaviour was inspected in source.
- A native in-flight breach event was not experimentally confirmed.
These results must not be presented as equivalent.
7.4 Guided Velocity Avoidance Investigation
A controlled boundary-approach experiment was performed to investigate the interaction between Guided velocity commands and native ArduPilot fence avoidance.

The relevant runtime configuration was:
Parameter	Value
FENCE_RADIUS	40 m
FENCE_MARGIN	2 m
FENCE_MARGIN_XY	0 m (uses FENCE_MARGIN)
AVOID_ENABLE	3
AVOID_BEHAVE	0 (Slide)
AVOID_MARGIN	2 m
FENCE_ACTION	0 (Report Only)
AVOID_ENABLE = 3 enables both fence avoidance and proximity-based avoidance.

During the experiment, the UAV approached the circular fence using a commanded northward velocity of 0.25 m/s.

The measured distance from home increased from approximately 31.42 m to 37.95 m, after which the UAV remained near that distance for the remainder of the test.

The experiment ended after reaching the configured maximum duration of 60 seconds.

The recorded results were:
Measurement	Observation
Initial distance	31.42 m
Fence radius	40 m
Configured fence margin	2 m
Expected margin boundary	38 m
Final observed distance	37.95 m
FENCE_STATUS	0
Recorded breach count	0
No native in-flight fence breach was recorded.

The expected safe boundary based on the configured horizontal fence margin was:
\[
R_{\mathrm{safe}} = R_{\mathrm{fence}} - M_{\mathrm{fence}}
\]

\[
R_{\mathrm{safe}} = 40 - 2 = 38\text{ m}
\]

The observed plateau of approximately 37.95 m was consistent with this safe boundary.
Source-code investigation
ArduPilot source inspection identified the following execution path:
1. Guided mode processes velocity commands.
2. ModeGuided::velaccel_control_run() invokes AC_Avoid::adjust_velocity_NED_m().
3. The avoidance controller invokes adjust_velocity().
4. Fence avoidance is processed through adjust_velocity_fence().
5. Circular fence handling is performed by adjust_velocity_circle_fence().
6. The avoidance controller modifies the desired velocity before it reaches the position controller.
The circular fence avoidance implementation obtains the configured fence radius and horizontal margin when calculating the safe stopping region.

With Slide behaviour enabled, the controller can modify the desired velocity to keep the predicted stopping position within the safe region.

This source-code path provides an explanation consistent with the observed near-boundary stabilization.
DataFlash evidence
DataFlash log 16 contained SA (Simple Avoidance) records.

These records include desired and modified velocity components.

For example, one recorded sample showed:
- Desired X velocity: 0.2500 m/s.
- Modified X velocity: approximately 0.2425 m/s.
Subsequent records showed further changes to the desired velocity during the approach.

These records provide runtime evidence that the avoidance controller was processing and modifying velocity commands.

The records do not independently attribute every modification to the circular fence subsystem. AVOID_ENABLE = 3 also enables proximity avoidance.

The interpretation therefore considers the runtime parameters, obstacle-free test environment, source-code execution path and measured position together.
Interpretation
The observed near-boundary plateau is strongly consistent with native ArduPilot fence avoidance operating with a 2 m margin and Slide behaviour.

The experiment provides evidence of velocity-based avoidance before the configured circular boundary was crossed.

It does not demonstrate an actual in-flight fence breach or establish that the UAV can never cross the boundary under other operating conditions.
8. Results and Discussion
The experiment demonstrates that a Python-based geofence monitor can acquire GPS telemetry from ArduPilot SITL, calculate distance from home, classify the UAV position and record state transitions.

The unit tests establish the correctness of the configured distance classification boundaries for the tested cases.

The telemetry tests additionally verify handling of missing heartbeats, invalid GPS fix quality, missing position messages, stale position data and connection cleanup.

Live telemetry observations demonstrate the monitor's operation during simulated UAV movement.

The native ArduPilot implementation provides a separate geofence validation and avoidance mechanism.

Guided destination validation was observed through rejected commands targeting positions outside the configured circular boundary.

A separate Guided velocity experiment demonstrated near-boundary stabilization at approximately 37.95 m.

This observation was consistent with the configured 2 m horizontal fence margin and Slide avoidance behaviour.

Source-code inspection and DataFlash Simple Avoidance records provided supporting evidence that the avoidance controller was modifying velocity commands.

However, the DataFlash records do not independently distinguish fence avoidance from proximity avoidance.

An actual native in-flight fence breach was not recorded during these experiments.

Overall, the experiments validate the Python monitoring implementation and provide experimental observations of its interaction with native ArduPilot geofence and avoidance mechanisms.
9. Limitations
- The experiment was performed entirely in simulation.
- No physical UAV or real-world GPS hardware was used.
- Native in-flight boundary crossing was not experimentally confirmed.
- Guided destination rejection and in-flight fence breach are separate behaviours.
- The Python monitor classifies and logs geofence states; it does not independently command the UAV to return home.
- The Python warning threshold and native ArduPilot margin threshold are configured differently.
- DataFlash velocity modifications do not independently distinguish fence avoidance from proximity avoidance.
- The observed near-boundary stabilization is consistent with the configured fence margin, but does not establish behaviour under every flight condition.
- The experiment does not establish real-world positioning accuracy or operational flight safety.
10. Conclusion
The AeroSim geofence monitoring implementation was successfully developed and validated through 21 unit tests and live SITL telemetry experiments.

The implementation demonstrates GPS-based geographical monitoring, distance calculation, boundary-state classification, telemetry validation and event logging.

Native ArduPilot Guided destination validation was investigated, with destinations outside the configured circular boundary being rejected.

A separate Guided velocity experiment demonstrated near-boundary stabilization at approximately 37.95 m.

Source-code inspection and DataFlash records provided supporting evidence consistent with native fence avoidance using the configured 2 m margin and Slide behaviour.

Although the experiments demonstrate geofence monitoring, destination validation and near-boundary avoidance, an actual native in-flight fence breach was not experimentally confirmed.

The geofence module is therefore considered validated for its current software monitoring and integration scope, with further native breach testing remaining future work.
