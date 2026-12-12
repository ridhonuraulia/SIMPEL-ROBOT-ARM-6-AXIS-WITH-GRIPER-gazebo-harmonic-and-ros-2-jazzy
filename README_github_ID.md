# 🤖 Robot Arm 6-Axis + Gripper — Gazebo Harmonic · ROS 2 Jazzy

**Bahasa:** [Bahasa Indonesia](README.md) · [English](README_EN.md) · [GitHub ID](README_github_ID.md) · [GitHub EN](README_github_EN.md)

![ROS 2](https://img.shields.io/badge/ROS_2-Jazzy-22314E?logo=ros&logoColor=white)
![Gazebo](https://img.shields.io/badge/Gazebo-Harmonic-F58113)
![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04_LTS-E95420?logo=ubuntu&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.6%2B-5C3EE8?logo=opencv&logoColor=white)
![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)

Simulasi **robot arm 6 axis** dengan **lengan capit (parallel gripper)** di ujungnya,
berjalan di **Gazebo Harmonic** dan dikendalikan penuh oleh **ROS 2 Jazzy**.
Dilengkapi **GUI OpenCV berisi slider** untuk mengatur sudut setiap sendi secara
real-time, plus preview kinematik 2D yang langsung mengikuti slider.

| Gazebo Harmonic | GUI OpenCV |
|---|---|
| ![Robot arm di Gazebo](docs/gazebo_arm.png) | ![GUI OpenCV](docs/opencv_gui.png) |

---

## Daftar Isi

- [Fitur Utama](#fitur-utama)
- [Spesifikasi Robot](#spesifikasi-robot)
- [Persyaratan](#persyaratan)
- [Mulai Cepat](#mulai-cepat)
- [Cara Mengoperasikan](#cara-mengoperasikan)
- [Struktur Proyek](#struktur-proyek)
- [Arsitektur Sistem](#arsitektur-sistem)
- [Topik ROS 2](#topik-ros-2)
- [Kustomisasi](#kustomisasi)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Kontribusi](#kontribusi)
- [Lisensi](#lisensi)
- [Jejak AI & Kredit](#jejak-ai--kredit)

---

## Fitur Utama

- ✅ **6 sumbu putar** (base yaw, shoulder, elbow, wrist roll, wrist pitch, tool roll)
  dengan limit realistis.
- ✅ **Parallel gripper 2 jari** (prismatic, bukaan 0–35 mm per jari).
- ✅ **URDF/Xacro** modular dengan macro inertia untuk link box dan cylinder.
- ✅ **Gazebo Harmonic** — dunia lengkap: lantai, cahaya matahari, dan kubus target 5 cm.
- ✅ **ros2_control** melalui plugin `gz_ros2_control` dengan `JointGroupPositionController`.
- ✅ **GUI OpenCV** — 7 slider, preview forward kinematics 2D, top-view base, koordinat Tool XYZ.
- ✅ **Status controller real-time** (`ONLINE` / `WAITING`) langsung di jendela GUI.
- ✅ **RViz2 preview** tanpa perlu menjalankan Gazebo (`display.launch.py`).
- ✅ **Skrip build & run** satu perintah (`build.sh`, `run.sh`).
- ✅ Sudah **diuji end-to-end**: slider → topik → controller → fisika Gazebo → `/joint_states`.

---

## Spesifikasi Robot

### Rantai kinematika

```
base_link
  └─ J1 (yaw / Z)      -> link1   (kolom putar)
      └─ J2 (pitch / Y) -> link2  (upper arm, 0.34 m)
          └─ J3 (pitch / Y) -> link3 (forearm, 0.30 m)
              └─ J4 (roll / Z) -> link4 (wrist roll)
                  └─ J5 (pitch / Y) -> link5 (wrist pitch)
                      └─ J6 (roll / Z) -> link6 (tool flange)
                          └─ fixed -> gripper_base
                              ├─ left_finger_joint  (prismatic +Y)
                              └─ right_finger_joint (prismatic -Y)
```

### Tabel sendi

| Joint | Nama | Tipe | Axis | Limit | Kecepatan |
|---|---|---|---|---|---|
| `joint1` | Base yaw | revolute | Z | −180° … +180° | 2.0 rad/s |
| `joint2` | Shoulder pitch | revolute | Y | −120° … +70° | 2.0 rad/s |
| `joint3` | Elbow pitch | revolute | Y | −150° … +150° | 2.0 rad/s |
| `joint4` | Wrist roll | revolute | Z | −180° … +180° | 3.0 rad/s |
| `joint5` | Wrist pitch | revolute | Y | −120° … +120° | 3.0 rad/s |
| `joint6` | Tool roll | revolute | Z | −180° … +180° | 3.0 rad/s |
| `left_finger_joint` | Capit kiri | prismatic | +Y | 0 … 0.035 m | 0.15 m/s |
| `right_finger_joint` | Capit kanan | prismatic | −Y | 0 … 0.035 m | 0.15 m/s |

| Parameter | Nilai |
|---|---|
| Jangkauan maksimum | ±0.99 m dari sumbu bahu |
| Tinggi maksimum (tegak) | ±1.10 m |
| Massa total | ±17.1 kg (base 8 kg) |
| Rate kontrol | 100 Hz |
| Step fisika | 1 ms |
| Kubus target | 5×5×5 cm |

---

## Persyaratan

| Perangkat lunak | Versi diuji |
|---|---|
| Ubuntu | 24.04 LTS |
| ROS 2 | Jazzy |
| Gazebo | Harmonic (gz sim 8.15) |
| ros2_control | 4.48 |
| Python | 3.12 |
| OpenCV | 4.6+ |

Paket ROS yang dibutuhkan:

```bash
sudo apt install \
  ros-jazzy-ros-gz ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge \
  ros-jazzy-gz-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-controller-manager ros-jazzy-joint-state-broadcaster \
  ros-jazzy-xacro ros-jazzy-robot-state-publisher ros-jazzy-rviz2 \
  python3-opencv
```

---

## Mulai Cepat

```bash
# 1. Clone / masuk ke workspace
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws

# 2. Build
./build.sh

# 3. Jalankan simulasi + GUI OpenCV
./run.sh
```

Selesai. Gazebo akan terbuka, robot di-spawn, ketiga controller diaktifkan
otomatis, lalu jendela OpenCV muncul dengan 7 slider.

### Build manual

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select robot_arm_6axis --symlink-install
source install/setup.bash
ros2 launch robot_arm_6axis gazebo.launch.py
```

### Opsi launch

| Opsi | Default | Fungsi |
|---|---|---|
| `gui:=true/false` | `true` | Ikut membuka GUI slider OpenCV |
| `headless:=true/false` | `false` | Gazebo tanpa jendela (server saja) |
| `world:=/path/world.sdf` | `arm_world.sdf` | Ganti dunia Gazebo |
| `use_sim_time:=true/false` | `true` | Pakai clock simulasi |

---

## Cara Mengoperasikan

### 1. Jalankan seluruh sistem

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
./run.sh
```

Tunggu ±10 detik sampai controller aktif. Indikator di GUI akan berubah dari
`WAITING FOR CONTROLLER...` menjadi **`CONTROLLER ONLINE`**.

### 2. Gunakan slider

| Slider | Fungsi | Range |
|---|---|---|
| `J1` | Base yaw (putar seluruh lengan) | 0–100 → −180° … +180° |
| `J2` | Shoulder pitch | 0–100 → −120° … +70° |
| `J3` | Elbow pitch | 0–100 → −150° … +150° |
| `J4` | Wrist roll | 0–100 → −180° … +180° |
| `J5` | Wrist pitch | 0–100 → −120° … +120° |
| `J6` | Tool roll | 0–100 → −180° … +180° |
| `GRIP` | Bukaan capit | 0–100 → 0 … 35 mm per jari |

Tombol keyboard:

| Tombol | Aksi |
|---|---|
| `R` | Reset semua slider ke posisi awal |
| `Q` / `ESC` | Keluar |

### 3. Jalankan GUI terpisah (opsional)

```bash
# Terminal 1 — Gazebo saja
./run.sh gui:=false

# Terminal 2 — GUI OpenCV
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run robot_arm_6axis arm_slider_gui.py
```

### 4. Preview di RViz (tanpa Gazebo)

```bash
ros2 launch robot_arm_6axis display.launch.py
```

### 5. Kirim perintah manual lewat topik

```bash
# 6 sudut sendi (radian)
ros2 topic pub --once /arm_controller/commands \
  std_msgs/msg/Float64MultiArray \
  "{data: [0.5, -0.4, 0.7, 0.3, -0.5, 1.0]}"

# bukaan capit (meter per jari)
ros2 topic pub --once /gripper_controller/commands \
  std_msgs/msg/Float64MultiArray "{data: [0.02, 0.02]}"
```

### 6. Cek status

```bash
ros2 control list_controllers
ros2 topic echo /joint_states --once
```

---

## Struktur Proyek

```
PROJEK_OPENCODE/
├── README.md                     # ringkasan umum (ID)
├── README_EN.md                  # ringkasan umum (EN)
├── README_github_ID.md           # edisi GitHub (ID)
├── README_github_EN.md           # edisi GitHub (EN)
├── LICENSE                       # Apache-2.0
├── NOTICE
├── docs/                         # screenshot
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

## Arsitektur Sistem

```
┌──────────────────────────┐
│  OpenCV GUI (rclpy)      │
│  7 slider + preview FK   │
└────────────┬─────────────┘
             │ Float64MultiArray (rad / m)
             ▼
┌─────────────────────────────────────────┐
│ ros2_control                            │
│  arm_controller      (6 joint)          │
│  gripper_controller  (2 finger)         │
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
│ Gazebo Harmonic (fisika 1 ms)           │
└────────────┬────────────────────────────┘
             │ joint_states
             ▼
┌─────────────────────────────────────────┐
│ robot_state_publisher → /tf, /tf_static │
└─────────────────────────────────────────┘
```

---

## Topik ROS 2

| Topik | Tipe | Arah | Isi |
|---|---|---|---|
| `/arm_controller/commands` | `std_msgs/Float64MultiArray` | GUI → kontroler | 6 sudut (radian) |
| `/gripper_controller/commands` | `std_msgs/Float64MultiArray` | GUI → kontroler | 2 posisi jari (meter) |
| `/joint_states` | `sensor_msgs/JointState` | kontroler → ROS | posisi & kecepatan |
| `/robot_description` | `std_msgs/String` | RSP | URDF hasil xacro |
| `/clock` | `rosgraph_msgs/Clock` | Gazebo → ROS | waktu simulasi |
| `/tf`, `/tf_static` | `tf2_msgs` | RSP | transformasi link |

---

## Kustomisasi

| Ingin mengubah | Edit di |
|---|---|
| Limit / kecepatan sendi | `<limit>` pada `urdf/robot_arm_6axis.urdf.xacro` + list `JOINTS` di GUI |
| Bentuk & massa link | geometry + macro inertia pada xacro |
| Rate controller | `config/controllers.yaml` |
| Dunia Gazebo | `worlds/arm_world.sdf` atau `world:=...` |
| Warna robot | material URDF dan blok `<gazebo>` |
| Topik perintah | `config/controllers.yaml` + publisher di GUI |

Validasi URDF setelah diubah:

```bash
xacro src/robot_arm_6axis/urdf/robot_arm_6axis.urdf.xacro > /tmp/check.urdf
check_urdf /tmp/check.urdf
```

---

## Troubleshooting

| Gejala | Solusi |
|---|---|
| `No executable found` | `chmod +x src/robot_arm_6axis/scripts/*.py`, lalu build ulang |
| GUI `WAITING FOR CONTROLLER` | Tunggu ±10 detik; cek `ros2 control list_controllers` |
| Controller gagal load | Lihat log `gazebo-1`; pastikan `controllers.yaml` valid dan `gz_ros2_control` terpasang |
| Label slider tidak terbaca | Script menyalin font DejaVu otomatis; manual: salin `DejaVuSans.ttf` ke `<site-packages>/cv2/qt/fonts/` |
| Gazebo gagal render (`libEGL ... dri2`) | `LIBGL_ALWAYS_SOFTWARE=1 ./run.sh` atau `headless:=true` |
| Robot bergetar / jatuh | Naikkan `damping` joint atau massa base |
| `KDL does not support a root link with inertia` | Peringatan RViz saja, aman |

---

## Roadmap

- [x] Model 6-DOF + parallel gripper
- [x] Gazebo Harmonic + ros2_control
- [x] GUI OpenCV dengan slider
- [x] Preview FK 2D & top-view
- [ ] Integrasi **MoveIt 2** untuk perencanaan lintasan
- [ ] Kamera + **pick-and-place berbasis visi** (OpenCV)
- [ ] `JointTrajectoryController` + gerakan halus
- [ ] Dukungan **hardware interface** untuk robot fisik (ROS 2 Control)
- [ ] Sensor tambahan (kamera depth, IMU, force/torque)

---

## Kontribusi

Kontribusi sangat diterima!

1. Fork repositori ini.
2. Buat branch baru: `git checkout -b fitur/nama-fitur`.
3. Commit perubahan: `git commit -m "feat: tambah fitur X"`.
4. Push: `git push origin fitur/nama-fitur`.
5. Buka Pull Request.

Untuk perubahan besar, buka Issue terlebih dahulu agar kita bisa
berdiskusi tentang arah dan desainnya.

---

## Lisensi

Proyek ini dirilis di bawah **Apache License 2.0**.

- Teks lisensi lengkap: [LICENSE](LICENSE)
- Atribusi: [NOTICE](NOTICE)

Anda bebas menggunakan, memodifikasi, dan mendistribusikan proyek ini,
termasuk untuk keperluan komersial, selama ketentuan lisensi dipatuhi.

---

## Jejak AI & Kredit

Proyek ini dibangun melalui kolaborasi **manusia–AI**.

| Peran | Kontribusi |
|---|---|
| **DeepSeek V4.1 Flash** (model AI, via **OpenCode**) | Menulis model URDF/Xacro, dunia Gazebo, launch file, konfigurasi `ros2_control`, GUI OpenCV, dokumentasi, serta menjalankan build dan pengujian di Ubuntu 24.04. |
| **Ridho** (manusia) | **Pengamat (observer) sekaligus editor** — menentukan tujuan proyek, meninjau hasil, mengoreksi, dan menyetujui setiap perubahan. |

- **Model AI:** DeepSeek V4.1 Flash
- **Tanggal:** Desember 2026
- **Lingkungan:** Ubuntu 24.04 LTS · ROS 2 Jazzy · Gazebo Harmonic 8.15 · Python 3.12 · OpenCV

> **Transparansi:** kode dan dokumentasi di repositori ini dihasilkan dengan
> bantuan AI, lalu ditinjau dan diedit oleh manusia. Klaim pada bagian
> pengujian telah diverifikasi dengan benar-benar menjalankan perangkat lunaknya.

---

<p align="center">
  Dibuat dengan 🤖 + ☕ · <b>Robot Arm 6-Axis</b> · Apache-2.0
</p>
