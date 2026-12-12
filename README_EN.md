# Robot Arm 6-Axis + Gripper — Gazebo Harmonic + ROS 2 Jazzy

**Language:** [Bahasa Indonesia](README.md) · [English](README_EN.md) · [GitHub ID](README_github_ID.md) · [GitHub EN](README_github_EN.md)

A **6-axis robotic arm** simulation with a **parallel gripper**, driven by
**ROS 2 Jazzy** and **Gazebo Harmonic**, plus an **OpenCV GUI with sliders**
to control every joint angle in real time.

Developed and tested on **Ubuntu 24.04 LTS** with **ROS 2 Jazzy**,
**Gazebo Harmonic (gz sim 8.15)**, **ros2_control 4.48**, and **OpenCV**.

## Preview

| Gazebo Harmonic | OpenCV slider GUI |
|---|---|
| ![Arm in Gazebo](docs/gazebo_arm.png) | ![OpenCV GUI](docs/opencv_gui.png) |

---

## 1. What is included

| Component | Description |
|---|---|
| Robot model | URDF/Xacro, 6 revolute joints + 2-finger prismatic gripper |
| Simulator | Gazebo Harmonic world (`arm_world.sdf`) with ground, sun and a target cube |
| Control | `ros2_control` through the `gz_ros2_control` plugin |
| Controllers | `joint_state_broadcaster`, `arm_controller`, `gripper_controller` |
| Control GUI | Python + OpenCV + rclpy, 7 sliders (J1–J6 + GRIP) |
| Alternative view | RViz2 + `joint_state_publisher_gui` (`display.launch.py`) |
| Helper scripts | `build.sh`, `run.sh` |

### Directory structure

```
PROJEK_OPENCODE/
├── README.md                          <- Indonesian overview
├── README_EN.md                       <- this file
├── README_github_ID.md                <- GitHub edition (ID)
├── README_github_EN.md                <- GitHub edition (EN)
├── LICENSE                            <- Apache-2.0
├── NOTICE
├── docs/                              <- screenshots
└── robot_arm_ws/                      <- ROS 2 workspace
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

## 2. Robot specification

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

- Maximum reach: ≈ 0.99 m from the shoulder axis
- Maximum height (upright): ≈ 1.10 m
- Total mass: ≈ 17.1 kg (8 kg base for stability)
- A 5×5×5 cm target cube is provided for grasping practice

---

## 3. Requirements

| Software | Version tested |
|---|---|
| Ubuntu | 24.04 LTS |
| ROS 2 | Jazzy |
| Gazebo | Harmonic (gz sim 8.15) |
| ros2_control | 4.48 |
| Python | 3.12 |
| OpenCV | 4.6+ |
| Packages | `ros_gz_sim`, `ros_gz_bridge`, `gz_ros2_control`, `ros2_controllers`, `xacro`, `robot_state_publisher`, `rviz2` |

Check everything is available:

```bash
source /opt/ros/jazzy/setup.bash
ros2 pkg list | grep -E "ros_gz|gz_ros2_control|controller_manager"
```

---

## 4. Build and run

### Quick start

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
./build.sh        # build once
./run.sh          # Gazebo + OpenCV GUI
```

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

Examples:

```bash
# Gazebo only, then start the GUI separately
./run.sh gui:=false
ros2 run robot_arm_6axis arm_slider_gui.py

# No Gazebo window at all
./run.sh headless:=true gui:=false

# Preview the URDF in RViz without Gazebo
ros2 launch robot_arm_6axis display.launch.py
```

---

## 5. OpenCV slider GUI

Script: `robot_arm_6axis/scripts/arm_slider_gui.py`

Features:

- **7 trackbar sliders**: `J1` … `J6` (0–100, mapped to joint limits) + `GRIP`
- Live joint angles displayed in degrees
- **2D kinematic preview** (forward kinematics) on the left
- **Top-view** indicator for the base yaw (J1)
- **Tool XYZ** coordinates from forward kinematics
- `CONTROLLER ONLINE / WAITING` status indicator
- Keyboard: **R** = reset, **Q / ESC** = quit

Slider mapping:

| Slider | Slider range | Joint range |
|---|---|---|
| `J1` | 0–100 | −180° … +180° |
| `J2` | 0–100 | −120° … +70° |
| `J3` | 0–100 | −150° … +150° |
| `J4` | 0–100 | −180° … +180° |
| `J5` | 0–100 | −120° … +120° |
| `J6` | 0–100 | −180° … +180° |
| `GRIP` | 0–100 | 0 … 0.035 m per finger |

> Slider input only reaches the robot when `arm_controller` and
> `gripper_controller` are `active`. Check with `ros2 control list_controllers`.

---

## 6. ROS 2 interfaces

| Topic | Type | Direction | Payload |
|---|---|---|---|
| `/arm_controller/commands` | `std_msgs/Float64MultiArray` | GUI → controller | 6 joint angles (rad) |
| `/gripper_controller/commands` | `std_msgs/Float64MultiArray` | GUI → controller | 2 finger positions (m) |
| `/joint_states` | `sensor_msgs/JointState` | controller → ROS | positions / velocities |
| `/robot_description` | `std_msgs/String` | RSP | generated URDF |
| `/clock` | `rosgraph_msgs/Clock` | Gazebo → ROS | simulation time |
| `/tf`, `/tf_static` | `tf2_msgs` | RSP | link transforms |

Manual command examples:

```bash
ros2 topic pub --once /arm_controller/commands \
  std_msgs/msg/Float64MultiArray \
  "{data: [0.5, -0.4, 0.7, 0.3, -0.5, 1.0]}"

ros2 topic pub --once /gripper_controller/commands \
  std_msgs/msg/Float64MultiArray "{data: [0.02, 0.02]}"
```

### Data flow

```
OpenCV GUI (rclpy)
   │  Float64MultiArray (rad / m)
   ▼
ros2_control: JointGroupPositionController
   │
   ▼
gz_ros2_control: GazeboSimSystem
   │
   ▼
Gazebo Harmonic (physics)
   │
   ▼
joint_state_broadcaster ──► /joint_states ──► robot_state_publisher ──► /tf
```

---

## 7. Customisation

- **Joint limits** → edit `<limit>` in `urdf/robot_arm_6axis.urdf.xacro`
  and keep the `JOINTS` list in `scripts/arm_slider_gui.py` in sync.
- **Controller rate / initial state** → `config/controllers.yaml` and
  `<state_interface>` entries in the URDF.
- **Link geometry** → edit the geometry and inertia in the xacro
  (`box_inertia` / `cylinder_inertia` macros).
- **World** → `worlds/arm_world.sdf`, or override with `world:=...`.
- **Colours** → materials in the URDF and the `<gazebo>` material blocks.

Validate after editing the URDF:

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
source /opt/ros/jazzy/setup.bash && source install/setup.bash
xacro src/robot_arm_6axis/urdf/robot_arm_6axis.urdf.xacro > /tmp/check.urdf
check_urdf /tmp/check.urdf
```

---

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| `No executable found` for `arm_slider_gui.py` | `chmod +x src/robot_arm_6axis/scripts/*.py`, then rebuild |
| GUI shows `WAITING FOR CONTROLLER` | Controllers are not up yet; wait ~10 s and check `ros2 control list_controllers` |
| Controllers fail to load | Inspect the `gazebo-1` log; verify `controllers.yaml` and that `gz_ros2_control` is installed |
| Slider labels are invisible | The script copies a DejaVu font automatically; otherwise copy `DejaVuSans.ttf` into `<site-packages>/cv2/qt/fonts/` |
| Gazebo fails to render (`libEGL ... dri2`) | Run `LIBGL_ALWAYS_SOFTWARE=1 ./run.sh` or use `headless:=true` |
| Robot shakes / tips over | The base is 8 kg; increase joint `damping` or base mass |
| `KDL does not support a root link with inertia` | Warning only (RViz); harmless for simulation |

---

## 9. Test status

Verified on this machine:

- ✅ `colcon build` succeeds
- ✅ `check_urdf` succeeds (full chain down to both fingers)
- ✅ Gazebo Harmonic loads the world, the model and the `gz_ros2_control` plugin
- ✅ All three controllers are `active`
- ✅ Position commands reach their targets exactly (e.g. J1 90°, J2 −120°, J3 150°, gripper 21 mm)
- ✅ The OpenCV GUI opens with all 7 sliders and the kinematic preview
- ✅ Moving the sliders actually moves the robot (verified via `/joint_states`)

---

## 10. License

Released under the **Apache License 2.0** — see [LICENSE](LICENSE) and [NOTICE](NOTICE).

You are free to use, modify and redistribute this project, including for
commercial purposes, provided that the terms of the license are respected.

---

## 11. AI provenance & credits

This project was built through a human–AI collaboration.

- **AI model:** **DeepSeek V4.1 Flash** (running through **OpenCode**)
- **AI role:** writing the URDF/Xacro model, Gazebo world, launch files,
  controller configuration, OpenCV GUI, documentation, and performing the
  build and tests on Ubuntu 24.04.
- **Human role:** **Ridho** — observer and editor; defined the project goals,
  reviewed the results, and approved the changes.
- **Date:** December 2026

> Disclosure: the code and documentation in this repository were generated
> with AI assistance and reviewed/edited by a human. All claims in the test
> section were verified by actually running the software.
