# 🤖 Robot Arm 6-Axis + Gripper — Gazebo Harmonic · ROS 2 Jazzy

**Language:** [Bahasa Indonesia](README.md) · [English](README_EN.md) · [GitHub ID](README_github_ID.md) · [GitHub EN](README_github_EN.md)

![ROS 2](https://img.shields.io/badge/ROS_2-Jazzy-22314E?logo=ros&logoColor=white)
![Gazebo](https://img.shields.io/badge/Gazebo-Harmonic-F58113)
![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04_LTS-E95420?logo=ubuntu&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.6%2B-5C3EE8?logo=opencv&logoColor=white)
![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)

A **6-axis robotic arm** simulation with a **parallel gripper**, running in
**Gazebo Harmonic** and fully driven by **ROS 2 Jazzy**. It ships with an
**OpenCV slider GUI** that controls every joint angle in real time, plus a 2D
kinematic preview that follows the sliders instantly.

| Gazebo Harmonic | OpenCV GUI |
|---|---|
| ![Arm in Gazebo](docs/gazebo_arm.png) | ![OpenCV GUI](docs/opencv_gui.png) |

---

## Table of Contents

- [Features](#features)
- [Robot Specification](#robot-specification)
- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [How to Operate](#how-to-operate)
- [Project Structure](#project-structure)
- [System Architecture](#system-architecture)
- [ROS 2 Topics](#ros-2-topics)
- [Customisation](#customisation)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [AI Provenance & Credits](#ai-provenance--credits)

---

## Features

- ✅ **6 revolute axes** (base yaw, shoulder, elbow, wrist roll, wrist pitch, tool roll)
  with realistic limits.
- ✅ **Parallel 2-finger gripper** (prismatic, 0–35 mm opening per finger).
- ✅ Modular **URDF/Xacro** with inertia macros for box and cylinder links.
- ✅ **Gazebo Harmonic** world: ground, sunlight, and a 5 cm target cube.
- ✅ **ros2_control** through the `gz_ros2_control` plugin with `JointGroupPositionController`.
- ✅ **OpenCV GUI** — 7 sliders, 2D forward-kinematics preview, base top view, Tool XYZ readout.
- ✅ **Live controller status** (`ONLINE` / `WAITING`) right inside the GUI.
- ✅ **RViz2 preview** without Gazebo (`display.launch.py`).
- ✅ **One-command build & run** (`build.sh`, `run.sh`).
- ✅ **Tested end-to-end**: sliders → topics → controller → Gazebo physics → `/joint_states`.

---

## Robot Specification

### Kinematic chain

```
base_link
  └─ J1 (yaw / Z)      -> link1   (rotating column)
      └─ J2 (pitch / Y) -> link2  (upper arm, 0.34 m)
          └─ J3 (pitch / Y) -> link3 (forearm, 0.30 m)
              └─ J4 (roll / Z) -> link4 (wrist roll)
                  └─ J5 (pitch / Y) -> link5 (wrist pitch)
                      └─ J6 (roll / Z) -> link6 (tool flange)
                          └─ fixed -> gripper_base
                              ├─ left_finger_joint  (prismatic +Y)
                              └─ right_finger_joint (prismatic -Y)
```

### Joint table

| Joint | Name | Type | Axis | Limit | Velocity |
|---|---|---|---|---|---|
| `joint1` | Base yaw | revolute | Z | −180° … +180° | 2.0 rad/s |
| `joint2` | Shoulder pitch | revolute | Y | −120° … +70° | 2.0 rad/s |
| `joint3` | Elbow pitch | revolute | Y | −150° … +150° | 2.0 rad/s |
| `joint4` | Wrist roll | revolute | Z | −180° … +180° | 3.0 rad/s |
| `joint5` | Wrist pitch | revolute | Y | −120° … +120° | 3.0 rad/s |
| `joint6` | Tool roll | revolute | Z | −180° … +180° | 3.0 rad/s |
| `left_finger_joint` | Left finger | prismatic | +Y | 0 … 0.035 m | 0.15 m/s |
| `right_finger_joint` | Right finger | prismatic | −Y | 0 … 0.035 m | 0.15 m/s |

| Parameter | Value |
|---|---|
| Maximum reach | ≈ 0.99 m from the shoulder axis |
| Maximum height (upright) | ≈ 1.10 m |
| Total mass | ≈ 17.1 kg (8 kg base) |
| Control rate | 100 Hz |
| Physics step | 1 ms |
| Target cube | 5×5×5 cm |

---

## Requirements

| Software | Tested version |
|---|---|
| Ubuntu | 24.04 LTS |
| ROS 2 | Jazzy |
| Gazebo | Harmonic (gz sim 8.15) |
| ros2_control | 4.48 |
| Python | 3.12 |
| OpenCV | 4.6+ |

Required ROS packages:

```bash
sudo apt install \
  ros-jazzy-ros-gz ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge \
  ros-jazzy-gz-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-controller-manager ros-jazzy-joint-state-broadcaster \
  ros-jazzy-xacro ros-jazzy-robot-state-publisher ros-jazzy-rviz2 \
  python3-opencv
```

---

## Quick Start

```bash
# 1. Enter the workspace
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws

# 2. Build
./build.sh

# 3. Launch simulation + OpenCV GUI
./run.sh
```

That's it. Gazebo opens, the robot is spawned, all three controllers are
activated automatically, and the OpenCV window appears with 7 sliders.

### Manual build

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select robot_arm_6axis --symlink-install
source install/setup.bash
ros2 launch robot_arm_6axis gazebo.launch.py
```

### Launch options

| Option | Default | Description |
|---|---|---|
| `gui:=true/false` | `true` | Also open the OpenCV slider GUI |
| `headless:=true/false` | `false` | Run Gazebo without a window (server only) |
| `world:=/path/world.sdf` | `arm_world.sdf` | Use a different Gazebo world |
| `use_sim_time:=true/false` | `true` | Use the simulation clock |

---

## How to Operate

### 1. Start everything

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
./run.sh
```

Wait ~10 seconds for the controllers to activate. The GUI indicator changes
from `WAITING FOR CONTROLLER...` to **`CONTROLLER ONLINE`**.

### 2. Use the sliders

| Slider | Function | Range |
|---|---|---|
| `J1` | Base yaw (rotate the whole arm) | 0–100 → −180° … +180° |
| `J2` | Shoulder pitch | 0–100 → −120° … +70° |
| `J3` | Elbow pitch | 0–100 → −150° … +150° |
| `J4` | Wrist roll | 0–100 → −180° … +180° |
| `J5` | Wrist pitch | 0–100 → −120° … +120° |
| `J6` | Tool roll | 0–100 → −180° … +180° |
| `GRIP` | Gripper opening | 0–100 → 0 … 35 mm per finger |

Keyboard shortcuts:

| Key | Action |
|---|---|
| `R` | Reset all sliders to the initial pose |
| `Q` / `ESC` | Quit |

### 3. Run the GUI separately (optional)

```bash
# Terminal 1 — Gazebo only
./run.sh gui:=false

# Terminal 2 — OpenCV GUI
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run robot_arm_6axis arm_slider_gui.py
```

### 4. Preview in RViz (no Gazebo)

```bash
ros2 launch robot_arm_6axis display.launch.py
```

### 5. Send manual commands

```bash
# 6 joint angles (radians)
ros2 topic pub --once /arm_controller/commands \
  std_msgs/msg/Float64MultiArray \
  "{data: [0.5, -0.4, 0.7, 0.3, -0.5, 1.0]}"

# gripper opening (metres per finger)
ros2 topic pub --once /gripper_controller/commands \
  std_msgs/msg/Float64MultiArray "{data: [0.02, 0.02]}"
```

### 6. Check status

```bash
ros2 control list_controllers
ros2 topic echo /joint_states --once
```

---

## Project Structure

```
PROJEK_OPENCODE/
├── README.md                     # general overview (ID)
├── README_EN.md                  # general overview (EN)
├── README_github_ID.md           # GitHub edition (ID)
├── README_github_EN.md           # GitHub edition (EN)
├── LICENSE                       # Apache-2.0
├── NOTICE
├── docs/                         # screenshots
└── robot_arm_ws/                 # ROS 2 workspace
    ├── build.sh
    ├── run.sh
    └── src/robot_arm_6axis/
        ├── package.xml
        ├── CMakeLists.txt
        ├── urdf/robot_arm_6axis.urdf.xacro
        ├── config/controllers.yaml
        ├── worlds/arm_world.sdf
        ├── launch/gazebo.launch.py
        ├── launch/display.launch.py
        ├── rviz/arm.rviz
        └── scripts/arm_slider_gui.py
```

---

## System Architecture

```
┌──────────────────────────┐
│  OpenCV GUI (rclpy)      │
│  7 sliders + FK preview  │
└────────────┬─────────────┘
             │ Float64MultiArray (rad / m)
             ▼
┌─────────────────────────────────────────┐
│ ros2_control                            │
│  arm_controller      (6 joints)         │
│  gripper_controller  (2 fingers)        │
│  joint_state_broadcaster                │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ gz_ros2_control :: GazeboSimSystem      │
└────────────┬────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────┐
│ Gazebo Harmonic (1 ms physics)          │
└────────────┬────────────────────────────┘
             │ joint_states
             ▼
┌─────────────────────────────────────────┐
│ robot_state_publisher → /tf, /tf_static │
└─────────────────────────────────────────┘
```

---

## ROS 2 Topics

| Topic | Type | Direction | Payload |
|---|---|---|---|
| `/arm_controller/commands` | `std_msgs/Float64MultiArray` | GUI → controller | 6 angles (rad) |
| `/gripper_controller/commands` | `std_msgs/Float64MultiArray` | GUI → controller | 2 finger positions (m) |
| `/joint_states` | `sensor_msgs/JointState` | controller → ROS | positions & velocities |
| `/robot_description` | `std_msgs/String` | RSP | generated URDF |
| `/clock` | `rosgraph_msgs/Clock` | Gazebo → ROS | simulation time |
| `/tf`, `/tf_static` | `tf2_msgs` | RSP | link transforms |

---

## Customisation

| What to change | Where |
|---|---|
| Joint limits / velocities | `<limit>` in `urdf/robot_arm_6axis.urdf.xacro` + `JOINTS` list in the GUI |
| Link shape & mass | geometry + inertia macros in the xacro |
| Controller rate | `config/controllers.yaml` |
| Gazebo world | `worlds/arm_world.sdf` or `world:=...` |
| Robot colours | URDF materials and `<gazebo>` blocks |
| Command topics | `config/controllers.yaml` + the GUI publisher |

Validate the URDF after editing:

```bash
xacro src/robot_arm_6axis/urdf/robot_arm_6axis.urdf.xacro > /tmp/check.urdf
check_urdf /tmp/check.urdf
```

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `No executable found` | `chmod +x src/robot_arm_6axis/scripts/*.py`, then rebuild |
| GUI shows `WAITING FOR CONTROLLER` | Wait ~10 s; check `ros2 control list_controllers` |
| Controllers fail to load | Inspect the `gazebo-1` log; verify `controllers.yaml` and `gz_ros2_control` |
| Slider labels are invisible | The script copies a DejaVu font automatically; manually copy `DejaVuSans.ttf` into `<site-packages>/cv2/qt/fonts/` |
| Gazebo fails to render (`libEGL ... dri2`) | `LIBGL_ALWAYS_SOFTWARE=1 ./run.sh` or use `headless:=true` |
| Robot shakes / tips over | Increase joint `damping` or the base mass |
| `KDL does not support a root link with inertia` | RViz warning only; harmless |

---

## Roadmap

- [x] 6-DOF model + parallel gripper
- [x] Gazebo Harmonic + ros2_control
- [x] OpenCV slider GUI
- [x] 2D FK preview & top view
- [ ] **MoveIt 2** motion planning integration
- [ ] Camera + **vision-based pick-and-place** (OpenCV)
- [ ] `JointTrajectoryController` + smooth trajectories
- [ ] **Hardware interface** support for a physical arm (ROS 2 Control)
- [ ] Additional sensors (depth camera, IMU, force/torque)

---

## Contributing

Contributions are very welcome!

1. Fork this repository.
2. Create a branch: `git checkout -b feature/my-feature`.
3. Commit your changes: `git commit -m "feat: add feature X"`.
4. Push: `git push origin feature/my-feature`.
5. Open a Pull Request.

For larger changes, please open an Issue first so we can discuss the design.

---

## License

This project is released under the **Apache License 2.0**.

- Full license text: [LICENSE](LICENSE)
- Attribution: [NOTICE](NOTICE)

You are free to use, modify and redistribute this project, including for
commercial purposes, as long as the license terms are respected.

---

## AI Provenance & Credits

This project was built through a **human–AI collaboration**.

| Role | Contribution |
|---|---|
| **DeepSeek V4.1 Flash** (AI model, via **OpenCode**) | Wrote the URDF/Xacro model, Gazebo world, launch files, `ros2_control` configuration, OpenCV GUI and documentation; ran the build and tests on Ubuntu 24.04. |
| **Ridho** (human) | **Observer and editor** — defined the project goals, reviewed the results, corrected and approved every change. |

- **AI model:** DeepSeek V4.1 Flash
- **Date:** December 2026
- **Environment:** Ubuntu 24.04 LTS · ROS 2 Jazzy · Gazebo Harmonic 8.15 · Python 3.12 · OpenCV

> **Transparency:** the code and documentation in this repository were
> generated with AI assistance and reviewed/edited by a human. Every claim in
> the test section was verified by actually running the software.

---

<p align="center">
  Built with 🤖 + ☕ · <b>Robot Arm 6-Axis</b> · Apache-2.0
</p>
