# Geofence Validation Experiment

## 1. Objective

Evaluate the integration of geographical boundary monitoring into
the AeroSim Software-in-the-Loop (SITL) UAV simulation.

The experiment evaluates:
- GPS telemetry acquisition through MAVLink.
- Distance calculation relative to the UAV home position.
- Geofence state classification.
- Warning and breach event logging.
- Comparison with native ArduPilot geofence behaviour.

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
`simulation/worlds/aerosim_geofence_test.sdf`.

The world retained the UAV model and required simulation plugins
while removing the obstacle models to isolate geofence testing.

## 3. Coordinate System

The Gazebo world uses East-North-Up (ENU) coordinates, while
ArduPilot uses North-East-Down (NED).

The model-specific Gazebo-to-NED transformation was inspected
to establish the coordinate relationship:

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

The monitor uses the Haversine formula to calculate
great-circle distance between the configured home position
and the current GPS position.

### 4.2 State Classification

The configured geofence radius is 40 metres, with a
5-metre warning zone.

| Distance from home | Python state |
|---|---|
| Below 35 m | INSIDE |
| 35 m to below 40 m | APPROACHING |
| 40 m or greater | BREACH |

The monitor validates GPS fix availability and position
freshness before evaluating the current position.

### 4.3 Event Logging

State transitions are recorded in JSON Lines format at:

`logs/geofence_events.jsonl`

Each event contains:
- UTC timestamp
- Geofence state
- Distance from home
- Latitude
- Longitude

Repeated readings in the same state are not logged as
new transition events.

## 5. Unit Testing

The geofence calculation and classification logic was
tested using Python's unittest framework.

The test suite covers:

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

**Result: 10/10 tests passed.**

Command:

`python -m unittest tests.test_geofence -v`

## 6. Live Telemetry Validation

The Python monitor successfully connected to ArduPilot SITL
through MAVLink.

The monitor obtained the home position and received valid
GPS telemetry.

Observed monitoring states included:

| Observed distance | Python state |
|---:|---|
| 0.00 m | INSIDE |
| 30.07 m | INSIDE |
| 34.27 m | INSIDE |
| 35.09 m | APPROACHING |
| 35.27 m | APPROACHING |
| 37.07 m | APPROACHING |
| 39.10 m | APPROACHING |
| 39.14 m | APPROACHING |

These observations demonstrate that the Python monitor
received live telemetry and updated its state as the
simulated UAV moved relative to home.

The monitor also recorded state transitions in its
JSONL event log.

## 7. Native ArduPilot Geofence Comparison

The native ArduPilot circular fence was configured with:

| Parameter | Value |
|---|---:|
| FENCE_ENABLE | 1 |
| FENCE_TYPE | 2 |
| FENCE_RADIUS | 40 m |
| FENCE_ACTION | 0 (Report Only) |
| FENCE_MARGIN | 2 m |
| FENCE_OPTIONS | 0 |

Source-code inspection established two distinct behaviours:

### 7.1 Guided Destination Validation

ArduPilot's Guided destination validation checks whether
a proposed destination lies within the circular fence.

The inspected implementation rejects a destination when
its distance from home is greater than the configured
circle radius.

The test attempts to command destinations beyond the
configured boundary were rejected.

DataFlash error records identified the navigation
destination-outside-fence error.

### 7.2 Native In-Flight Monitoring

The inspected native circular fence monitoring code
uses a greater-than-or-equal comparison for in-flight
breach detection.

The configured 2 m margin produces a native margin
threshold of 38 m.

The Python monitor uses a separate 35 m warning threshold.
Therefore, the two warning thresholds are intentionally
not identical.

Native FENCE_STATUS reports actual breach information;
margin warnings are handled separately.

### 7.3 Important Experimental Limitation

An actual native in-flight boundary crossing was not
successfully demonstrated in this experiment.

The Guided destination attempts were rejected before
the UAV reached the proposed outside positions.

Consequently:
- Guided destination rejection was observed.
- Python live monitoring was observed.
- Native in-flight breach behaviour was inspected in source.
- A native in-flight breach event was not experimentally
  confirmed.

These results must not be presented as equivalent.

### 7.4 Guided Velocity Avoidance Investigation

A controlled boundary-approach experiment was performed to investigate the interaction between Guided velocity commands and native ArduPilot fence avoidance.

The relevant runtime configuration was:

| Parameter | Value |
|---|---:|
| FENCE_RADIUS | 40 m |
| FENCE_MARGIN | 2 m |
| FENCE_MARGIN_XY | 0 m (uses FENCE_MARGIN) |
| AVOID_ENABLE | 3 |
| AVOID_BEHAVE | 0 (Slide) |
| AVOID_MARGIN | 2 m |
| FENCE_ACTION | 0 (Report Only) |

During the experiment, the UAV approached the circular fence using a commanded northward velocity of 0.25 m/s.

The measured distance from home increased from approximately 31.42 m to 37.95 m, after which the UAV remained near that distance for the remainder of the test. The experiment ended after the configured maximum duration. No native in-flight fence breach was recorded.

The expected safe boundary based on the configured horizontal fence margin was:

\[
R_{\mathrm{safe}} = R_{\mathrm{fence}} - M_{\mathrm{fence}}
\]

\[
R_{\mathrm{safe}} = 40 - 2 = 38\text{ m}
\]

The observed plateau of approximately 37.95 m was consistent with this safe boundary.

#### Source-code investigation

ArduPilot source inspection identified the following execution path:

1. Guided mode processes velocity commands.
2. `ModeGuided::velaccel_control_run()` invokes `AC_Avoid::adjust_velocity_NED_m()`.
3. The avoidance controller invokes `adjust_velocity_fence()`.
4. Circular fence handling is performed by `adjust_velocity_circle_fence()`.
5. The avoidance controller modifies the desired velocity before it reaches the position controller.

The circular fence avoidance implementation uses the configured fence radius and horizontal margin when calculating the safe stopping region.

#### DataFlash evidence

DataFlash log 16 contained `SA` (Simple Avoidance) records. These records include desired and modified velocity components.

For example, one recorded sample showed:

- Desired X velocity: 0.2500 m/s
- Modified X velocity: approximately 0.2425 m/s

Subsequent records showed further changes to the desired velocity during the approach.

These records provide runtime evidence that the avoidance controller was processing and modifying velocity commands. They are consistent with the source-code investigation and observed near-boundary behaviour.

The records do not independently attribute every modification to the circular fence subsystem. The interpretation therefore considers the runtime parameters, obstacle-free test environment and source-code execution path together.

#### Interpretation

The observed near-boundary plateau is strongly consistent with native ArduPilot fence avoidance operating with a 2 m margin and slide behaviour.

The experiment provides evidence of velocity-based avoidance before the configured circular boundary was crossed.

It does not demonstrate an actual in-flight fence breach or establish that the UAV can never cross the boundary under other operating conditions.

## 8. Results and Discussion

The experiment demonstrates that a Python-based geofence
monitor can acquire GPS telemetry from ArduPilot SITL,
calculate distance from home, classify the UAV position,
and record state transitions.

The unit tests establish the correctness of the configured
distance classification boundaries for the tested cases.

Live telemetry observations demonstrate the monitor's
operation during simulated UAV movement.

The native ArduPilot implementation provides a separate
geofence enforcement and monitoring mechanism. Its
destination validation behaviour was observed through
rejected Guided commands, while its in-flight monitoring
behaviour was examined through source-code inspection.

The different warning thresholds should be considered
when comparing the two systems.

## 9. Limitations

- The experiment was performed entirely in simulation.
- No physical UAV or real-world GPS hardware was used.
- Native in-flight boundary crossing was not experimentally
  confirmed.
- The Python monitor classifies and logs geofence states;
  it does not independently command the UAV to return home.
- The Python warning threshold and native ArduPilot margin
  threshold are configured differently.
- The experiment does not establish real-world positioning
  accuracy or operational flight safety.

## 10. Conclusion

The AeroSim geofence monitoring implementation was
successfully developed and validated through unit tests
and live SITL telemetry.

The implementation demonstrates GPS-based geographical
monitoring, boundary-state classification, and event
logging.

Native ArduPilot destination validation was also
investigated and observed to reject Guided destinations
outside the configured circular boundary.

Further validation of an actual native in-flight breach
event remains necessary before claiming complete
experimental validation of native geofence enforcement.
