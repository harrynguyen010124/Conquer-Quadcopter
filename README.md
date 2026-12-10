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
      - Issues: Unstable flight caused my positional drift and gyroscopic yaw drift (note: yaw was using the MPU6050 at this time, which had         no compass)
      - Result: Drone crash (broken main frame, secondary frame, landing legs, landing gear, arms, props, claw mechanism)
      - Iteration cycle: 1 day

- Third Test Flight (Nov 27, 2026) @Bare Cove Park, Hingham, Massachusetts
      - Fixes & Additions: Added positional hold using MTF01P flow sensor, yaw hold using QMC5883P Compass, and compass calibration code;            redesigned main frame, secondary frame, arms, landing legs, and landing leg gears to be more weight-efficient and a higher                   crash resistance; 3D printed all new parts within 3 days; Added foam for better impact resistance
      - The Test: Flight was more stabilized thanks to the positional hold, yaw remained unstabilized
      - Issue: Code logic error; compass heading remains fixed as electronics are first powered on, and does not update as the drone is              repositioned on the ground, causing the yaw stabilization to over-correct to a heading it shouldn't.
      - Result: Drone crashed and broke main frame, landing legs, landing gear, arms, props
      - Iteration cycle: 8 days

- Forth Test Flight (Dec 2, 2026) @Horn Pond, Woburn, Massachusetts
      - 

  
