# Robot Arm 6-Axis + Gripper — Gazebo Harmonic + ROS 2 Jazzy

**Bahasa:** [Bahasa Indonesia](README.md) · [English](README_EN.md) · [GitHub ID](README_github_ID.md) · [GitHub EN](README_github_EN.md)

Simulasi **robot arm 6 axis** dengan **lengan capit (parallel gripper)** di ujungnya,
lengkap dengan **GUI OpenCV berisi slider** untuk mengatur sudut tiap sendi.

Dibuat dan diuji di **Ubuntu 24.04 LTS**, **ROS 2 Jazzy**, **Gazebo Harmonic (gz sim 8.15)**,
**ros2_control 4.48**, dan **OpenCV**.

## Preview

| Gazebo Harmonic | GUI OpenCV (slider) |
|---|---|
| ![Robot arm di Gazebo](docs/gazebo_arm.png) | ![GUI OpenCV](docs/opencv_gui.png) |

---

## 1. Ringkasan yang sudah dibuat

| Komponen | Keterangan |
|---|---|
| Model robot | URDF/Xacro 6-DOF + gripper 2 jari (prismatic) |
| Simulator | Gazebo Harmonic `arm_world.sdf` (lantai, matahari, kubus target) |
| Kontroler | `ros2_control` via `gz_ros2_control` |
| Controller | `joint_state_broadcaster`, `arm_controller`, `gripper_controller` |
| GUI kontrol | Python + OpenCV + rclpy, 7 slider (J1–J6 + GRIP) |
| Visualisasi alternatif | RViz2 + `joint_state_publisher_gui` (`display.launch.py`) |
| Skrip bantu | `build.sh` dan `run.sh` |

### Struktur direktori

```
PROJEK_OPENCODE/
├── README.md                          <- ringkasan umum (ID, file ini)
├── README_EN.md                       <- ringkasan umum (EN)
├── README_github_ID.md                <- edisi GitHub (ID)
├── README_github_EN.md                <- edisi GitHub (EN)
├── LICENSE                            <- Apache-2.0
├── NOTICE                             <- atribusi
├── docs/                              <- screenshot
└── robot_arm_ws/                      <- ROS 2 workspace
    ├── build.sh                       <- build otomatis
    ├── run.sh                         <- jalankan simulasi
    └── src/robot_arm_6axis/
        ├── package.xml
        ├── CMakeLists.txt
        ├── urdf/
        │   └── robot_arm_6axis.urdf.xacro   <- model robot + ros2_control
        ├── config/
        │   └── controllers.yaml             <- konfigurasi controller
        ├── worlds/
        │   └── arm_world.sdf                <- dunia Gazebo Harmonic
        ├── launch/
        │   ├── gazebo.launch.py             <- launch utama simulasi
        │   └── display.launch.py            <- preview URDF di RViz
        ├── rviz/
        │   └── arm.rviz
        └── scripts/
            └── arm_slider_gui.py            <- GUI OpenCV + slider
```

---

## 2. Spesifikasi robot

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

- Jangkauan maksimum (reach): ±0.99 m dari sumbu bahu
- Tinggi maksimum (posisi tegak): ±1.10 m
- Massa total: ±17.1 kg (base 8 kg supaya stabil)
- Kubus target 5×5×5 cm ada di dunia untuk latihan grasping

---

## 3. Cara menjalankan

### Cara cepat (disarankan)

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
./build.sh        # build sekali saja
./run.sh          # Gazebo + GUI OpenCV
```

### Cara manual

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

Contoh:

```bash
# Gazebo saja, GUI OpenCV dijalankan terpisah
./run.sh gui:=false
ros2 run robot_arm_6axis arm_slider_gui.py

# Tanpa jendela Gazebo (server only)
./run.sh headless:=true gui:=false

# Preview model di RViz tanpa Gazebo
ros2 launch robot_arm_6axis display.launch.py
```

---

## 4. GUI OpenCV (slider sudut)

Program: `robot_arm_6axis/scripts/arm_slider_gui.py`

Fitur:
- **7 slider trackbar**: `J1` … `J6` (0–100, dipetakan ke limit sendi) + `GRIP`
- Nilai sudut ditampilkan real-time dalam derajat
- **Preview kinematik 2D** (forward kinematics) di kiri jendela
- Indikator **top view** untuk rotasi base (J1)
- Koordinat **Tool XYZ** hasil FK
- Indikator status `CONTROLLER ONLINE / WAITING`
- Tombol keyboard: **R** = reset, **Q / ESC** = keluar

Pemetaan slider:

| Slider | Range slider | Range sudut/output |
|---|---|---|
| `J1` | 0–100 | −180° … +180° |
| `J2` | 0–100 | −120° … +70° |
| `J3` | 0–100 | −150° … +150° |
| `J4` | 0–100 | −180° … +180° |
| `J5` | 0–100 | −120° … +120° |
| `J6` | 0–100 | −180° … +180° |
| `GRIP` | 0–100 | 0 … 0.035 m per jari |

> Agar perubahan slider sampai ke robot, `arm_controller` dan `gripper_controller`
> harus berstatus `active`. Cek dengan `ros2 control list_controllers`.

---

## 5. Topik & antarmuka ROS 2

| Topik | Tipe | Arah | Isi |
|---|---|---|---|
| `/arm_controller/commands` | `std_msgs/Float64MultiArray` | GUI → kontroler | 6 sudut (radian) |
| `/gripper_controller/commands` | `std_msgs/Float64MultiArray` | GUI → kontroler | 2 posisi jari (meter) |
| `/joint_states` | `sensor_msgs/JointState` | kontroler → ROS | posisi/kecepatan sendi |
| `/robot_description` | `std_msgs/String` | RSP | URDF hasil xacro |
| `/clock` | `rosgraph_msgs/Clock` | Gazebo → ROS | waktu simulasi |
| `/tf`, `/tf_static` | `tf2_msgs` | RSP | transformasi link |

Contoh kirim perintah manual:

```bash
ros2 topic pub --once /arm_controller/commands \
  std_msgs/msg/Float64MultiArray \
  "{data: [0.5, -0.4, 0.7, 0.3, -0.5, 1.0]}"

ros2 topic pub --once /gripper_controller/commands \
  std_msgs/msg/Float64MultiArray "{data: [0.02, 0.02]}"
```

### Alur data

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
Gazebo Harmonic (fisika)
   │
   ▼
joint_state_broadcaster ──► /joint_states ──► robot_state_publisher ──► /tf
```

---

## 6. Cara mengubah sesuatu

- **Sudut/limit sendi** → ubah `<limit>` di `urdf/robot_arm_6axis.urdf.xacro`,
  lalu samakan `min/max` pada list `JOINTS` di `scripts/arm_slider_gui.py`.
- **Kecepatan/posisi awal** → `config/controllers.yaml` dan `<state_interface>` di URDF.
- **Bentuk/link** → edit geometry + inertia di xacro (macro `box_inertia` / `cylinder_inertia`).
- **Dunia Gazebo** → `worlds/arm_world.sdf` atau override `world:=...`.
- **Warna** → material di URDF dan `<material>` pada blok `<gazebo>`.

Setelah mengubah URDF:

```bash
cd ~/Documents/PROJEK_OPENCODE/robot_arm_ws
source /opt/ros/jazzy/setup.bash && source install/setup.bash
xacro src/robot_arm_6axis/urdf/robot_arm_6axis.urdf.xacro > /tmp/check.urdf
check_urdf /tmp/check.urdf
```

---

## 7. Troubleshooting

| Gejala | Solusi |
|---|---|
| `No executable found` untuk `arm_slider_gui.py` | `chmod +x src/robot_arm_6axis/scripts/*.py` lalu build ulang |
| GUI muncul tapi `WAITING FOR CONTROLLER` | Controller belum aktif; tunggu ±10 detik, cek `ros2 control list_controllers` |
| Controller gagal load | Lihat log terminal `gazebo-1`; pastikan `controllers.yaml` benar dan `gz_ros2_control` terpasang |
| Label slider tidak terbaca | Script otomatis menyalin font DejaVu; jika tetap gagal, salin manual `DejaVuSans.ttf` ke `<site-packages>/cv2/qt/fonts/` |
| Gazebo gagal render (`libEGL ... dri2`) | Jalankan `LIBGL_ALWAYS_SOFTWARE=1 ./run.sh` atau pakai `headless:=true` |
| Robot jatuh/bergetar | Base sudah 8 kg; naikkan `damping` pada joint atau massa base |
| `KDL does not support a root link with inertia` | Peringatan saja (RViz), tidak memengaruhi simulasi |

---

## 8. Status pengujian

Semua sudah diuji pada mesin ini:

- ✅ `colcon build` sukses
- ✅ `check_urdf` sukses (rantai link lengkap sampai 2 jari)
- ✅ Gazebo Harmonic memuat dunia + model + plugin `gz_ros2_control`
- ✅ Ketiga controller berstatus `active`
- ✅ Perintah posisi mencapai target (contoh: J1 90°, J2 −120°, J3 150°, gripper 21 mm)
- ✅ GUI OpenCV tampil dengan 7 slider dan preview kinematik
- ✅ Slider GUI benar-benar menggerakkan robot (diverifikasi lewat `/joint_states`)

---

## 9. Lisensi

Proyek ini dirilis di bawah **Apache License 2.0**.

- Teks lisensi lengkap: [LICENSE](LICENSE)
- Atribusi: [NOTICE](NOTICE)

Anda bebas menggunakan, memodifikasi, dan mendistribusikan proyek ini,
termasuk untuk keperluan komersial, selama ketentuan lisensi dipatuhi.

---

## 10. Jejak AI & Kredit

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
