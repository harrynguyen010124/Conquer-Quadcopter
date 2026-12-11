# Conquer Quadcopter

Conquer is a quadcopter drone fully designed and built from scratch. The overarching goal of Conquer is to autonomously fly to its designated location using an on-board GPS module, retract its landing legs to land on uneven ground, and wirelessly control its claw mechanism over WiFi to retrieve objects.

## Overview

The drone was initially built with custom 3D-printed parts for the main frame, arms, and landing legs. I recently switched to a nylon F450 drone frame for better durability, and I'm using it during the testing phase.

Components: 
- MPU6050 GY521 IMU for pitch and roll stability
- HGLRC M100-5883 GPS and Compass module for yaw stability and GPS waypoint
- Teensy 4.0 as the main microcontroller
- MTF01P flow sensor for position hold during hover, and horizontal speed
- Raspberry Pi 5 for Mac-to-Drone wireless communication, and camera live feed integration
- 4S LIPO battery
- SunnySky X Series V3 X2220 V3 Brushless Motors (2 KG thrust each) x4
- 200 Amp fuse
- Oneshot 125 ESC x4
- NEMA 17 Stepper Motor for landing leg deploy and retraction + A4988 Driver
- 1045 Propellers
- Resistors, MOSFETS, LEDS


## Progress so far
- First Indoor Test (Nov 18, 2026)
  - This is the first fully assembled indoor test (drone remained grounded throughout)
  - Issue: Strong side-to-side oscillation caused by a negative sign on yaw PID; 1 propeller snapped, 3 resulted in cracks

- Second Test Flight (Nov 19, 2026) @Horn Pond, Woburn, Massachusetts
  - Fixes & Additions: Replaced propellers, fixed yaw signs
  - The Test: First ever liftoff, proven flight capabilities
  - Issues: Unstable flight caused by positional drift and gyroscopic yaw drift (note: yaw was using the MPU6050 at this time, which had         no compass)
  - Result: Drone crash (broken main frame, secondary frame, landing legs, landing gear, arms, props, claw mechanism)
  - Iteration cycle: 1 day

- Third Test Flight (Nov 27, 2026) @Bare Cove Park, Hingham, Massachusetts
  - Fixes & Additions: Added positional hold using MTF01P flow sensor, yaw hold using QMC5883P Compass, and compass calibration code;            redesigned main frame, secondary frame, arms, landing legs, and landing leg gears to be more weight-efficient and a higher                   crash resistance; 3D printed all new parts within 3 days; Added foam for better impact resistance
  - The Test: Flight was more stabilized thanks to the positional hold, yaw remained unstabilized
  - Issue: Code logic error; compass heading remains fixed as electronics are first powered on, and does not update as the drone is              repositioned on the ground, causing the yaw stabilization to over-correct to a heading it shouldn't.
  - Result: Drone crashed and broke main frame, landing legs, landing gear, arms, props
  - Iteration cycle: 8 days

- Fourth Test Flight (Dec 2, 2026) @Horn Pond, Woburn, Massachusetts
  - Fixes & Additions: Replaced props, and changed 3D PETG for nylon F450 drone frame, which has better durability during crashes. This
    shift is temporary to allow a faster testing iteration without risking breakage. Removed retractable landing legs and claw mechanism for     the time being; fixed code logic issue.
  - The Test: Much more stabilized yaw, and improved positional hold. PID tuned on-site. Proved stability capabilities.
  - Issues: The first couple of flights crashed due to using over-throttle or under-throttle (user error) and PID not fully tuned. 
  - Result: Drone crashed several times with a total of 5 snapped props. Main frame had little damage. Proved stability capabilities.
  - Iteration cycle: 4 days
 
- Fifth Test Flight (Dec 6, 2026) @Braintree, Massachusetts
  - Fixes & Additions: Replaced props, added autonomous hover to a specified height while maintaining positional hold and yaw hold. Also
    added autonomous forward flight.
  - The Test: Drone successfully hovered at the specified height. Proved autonomous hovering capability.
  - Issues: Although the drone would successfully hold its altitude at its specified height, yaw would not hold still. As yaw is fixed
    (on-site), the drone would start to accelerate and crash. Troubleshooting is under progress.
  - Result: Drone crashed several times, but successfully completed one of its two objectives
  - Iteration cycle: 4 days


## Media
- [Test flight videos (YouTube)](https://youtu.be/GZxZz48DnBA)

<table>
  <tr>
    <td align="center" width="33%">
      <img src="https://github.com/user-attachments/assets/c46fb576-6c2a-4002-9c06-134085caec0f" alt="Conquer drone" width="280" />
      <br />Conquer drone
    </td>
    <td align="center" width="33%">
      <img src="PCB/Conquer_Main_Board_Schematic.svg" alt="Conquer main board schematic" width="280" />
      <br />Main board schematic
    </td>
    <td align="center" width="33%">
      <img src="PCB/Conquer_PDB_Schematic.svg" alt="Conquer power board schematic" width="280" />
      <br />Power board schematic
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="3D/Conquer_Assembled.png" alt="Conquer assembled 3D design" width="280" />
      <br />Assembled 3D design
    </td>
  </tr>
</table>


## Credit
The flight controller code for Conquer is based on [dRehmFlight VTOL Flight Controller](https://github.com/nickrehm/dRehmFlight) by Nicholas Rehm (Beta 1.3), which is licensed under GPL-3.0. dRehmFlight provided the core stabilization, including the IMU reading, attitude estimation, and base PID control loops.

I made major changes and additions to the original code for this project, including:
  - Communication with the Raspberry Pi over serial to receive commands and send status back
  - An abort command from the Raspberry Pi that cuts the motors
  - Compass heading and yaw hold using the QMC5883P, with tilt compensation and compass failure detection
  - Compass calibration values for offset and scale
  - Position hold using the MTF01P optical-flow sensor, with filtering and an integral term
  - Autonomous hover to a set height, forward flight, and landing, with height and distance ramps
  - Automatic landed detection and reset after landing
  - Live tuning of hover, landing, and distance values from the Mac app
  - Landing leg deploy and retraction control with a NEMA 17 stepper, saving the leg position to memory
  - Servo control for the claw mechanism
  - Support for an IMU mounted upside down (accidental)


This modified code is released under the same GPL-3.0 license.


## FAA Compliance
Conquer weighs about 2 to 3.5 kg, which is over the FAA's 0.55 lb (250 g) limit, so the drone must be registered. To stay compliant with FAA rules:
  - Completed The Recreational UAS Safety Test (TRUST)
  - The drone is registered with the FAA, and its registration number is labeled on the drone
  - Flying in unrestricted areas outside of controlled airspace
  - Applied for authorization to fly in controlled airspace
  