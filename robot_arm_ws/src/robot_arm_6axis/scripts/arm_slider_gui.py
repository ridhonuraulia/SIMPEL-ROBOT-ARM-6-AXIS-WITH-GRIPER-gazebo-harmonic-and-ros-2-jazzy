#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================================
  ROBOT ARM 6-AXIS  -  OpenCV Slider Controller
============================================================================
  Menampilkan jendela OpenCV berisi SLIDER (trackbar) untuk mengatur sudut
  keenam sendi robot arm plus bukaan gripper.

  Program ini mengirim perintah posisi ke ros2_control melalui:

      /arm_controller/commands        std_msgs/msg/Float64MultiArray
                                      [j1, j2, j3, j4, j5, j6]  (radian)

      /gripper_controller/commands    std_msgs/msg/Float64MultiArray
                                      [left, right]             (meter)

  Prasyarat: Gazebo + controller sudah berjalan
      ros2 launch robot_arm_6axis gazebo.launch.py gui:=false
      ros2 run  robot_arm_6axis arm_slider_gui.py

  Keyboard:
      R = reset ke posisi awal
      Q / ESC = keluar
============================================================================
"""

import math
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray

# ---------------------------------------------------------------------------
#  KONFIGURASI SENDI
#  (min_deg, max_deg) HARUS konsisten dengan <limit> di URDF.
# ---------------------------------------------------------------------------
JOINTS = [
    # label            short   min     max    default(deg)
    ("J1  Base Yaw",    "J1", -180.0,  180.0,   0.0),
    ("J2  Shoulder",    "J2", -120.0,   70.0,   0.0),
    ("J3  Elbow",       "J3", -150.0,  150.0,   0.0),
    ("J4  Wrist Roll",  "J4", -180.0,  180.0,   0.0),
    ("J5  Wrist Pitch", "J5", -120.0,  120.0,   0.0),
    ("J6  Tool Roll",   "J6", -180.0,  180.0,   0.0),
]

GRIP_OPEN_M = 0.035          # bukaan maksimum tiap jari (meter) -> URDF limit

# Geometri untuk preview 2D (meter)
L_UPPER = 0.34               # bahu -> siku
L_FORE = 0.30                # siku -> pergelangan
L_WRIST = 0.20               # pergelangan -> ujung tool

# ---------------------------------------------------------------------------
#  WARNA (BGR)
# ---------------------------------------------------------------------------
C_BG      = (28, 30, 34)
C_PANEL   = (40, 44, 50)
C_PANEL2  = (48, 52, 60)
C_TEXT    = (235, 238, 242)
C_DIM     = (150, 155, 162)
C_BLUE    = (235, 135, 45)
C_ORANGE  = (45, 145, 250)
C_SILVER  = (205, 208, 212)
C_GREEN   = (90, 205, 95)
C_RED     = (70, 70, 225)
C_YELLOW  = (60, 220, 235)
C_GRID    = (52, 56, 64)


def _ensure_qt_fonts():
    """
    Beberapa build OpenCV (Qt) tidak menyertakan font sehingga label trackbar
    tidak tampil. Fungsi ini menyalin satu font DejaVu dari sistem ke folder
    font milik cv2 bila folder tersebut ada namun kosong. Aman bila gagal.
    """
    try:
        font_dir = Path(cv2.__file__).resolve().parent / 'qt' / 'fonts'
        if font_dir.is_dir() and any(font_dir.glob('*.ttf')):
            return
        sources = [
            Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
            Path('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'),
            Path('/usr/share/fonts/truetype/freefont/FreeSans.ttf'),
        ]
        src = next((p for p in sources if p.exists()), None)
        if src is None:
            for folder in ('/usr/share/fonts/truetype',
                           '/usr/share/fonts'):
                cands = list(Path(folder).rglob('*.ttf'))
                if cands:
                    src = cands[0]
                    break
        if src is None:
            return
        font_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(str(src), str(font_dir / 'DejaVuSans.ttf'))
    except Exception:
        pass


def slider_to_deg(value: int, lo: float, hi: float) -> float:
    return lo + (hi - lo) * (value / 100.0)


def deg_to_slider(deg: float, lo: float, hi: float) -> int:
    return int(round((deg - lo) / (hi - lo) * 100.0))


class ArmSliderGui(Node):
    def __init__(self):
        super().__init__('arm_slider_gui')

        self.arm_pub = self.create_publisher(
            Float64MultiArray, '/arm_controller/commands', 10)
        self.grip_pub = self.create_publisher(
            Float64MultiArray, '/gripper_controller/commands', 10)

        self.win = 'Robot Arm 6-Axis  |  OpenCV Slider Control'
        self.w = 1020
        self.h = 580

        _ensure_qt_fonts()

        cv2.namedWindow(self.win, cv2.WINDOW_AUTOSIZE)
        cv2.imshow(self.win, self._blank())
        cv2.waitKey(1)

        # Buat slider (trackbar) 0..100
        for _, short, lo, hi, default in JOINTS:
            init = deg_to_slider(default, lo, hi)
            cv2.createTrackbar(short, self.win, init, 100, lambda v: None)
        cv2.createTrackbar('GRIP', self.win, 20, 100, lambda v: None)

    # ---------------------------------------------------------------- utils
    def _blank(self):
        return np.full((self.h, self.w, 3), C_BG, dtype=np.uint8)

    def read_joints(self):
        """Baca slider -> (list radian, gripper meter)."""
        cmd = []
        for _, short, lo, hi, _d in JOINTS:
            v = cv2.getTrackbarPos(short, self.win)
            cmd.append(math.radians(slider_to_deg(v, lo, hi)))
        g = cv2.getTrackbarPos('GRIP', self.win) / 100.0 * GRIP_OPEN_M
        return cmd, g

    # ---------------------------------------------------------------- draw
    def _text(self, img, s, xy, scale=0.52, color=C_TEXT, thick=1,
              font=cv2.FONT_HERSHEY_SIMPLEX):
        cv2.putText(img, s, xy, font, scale, color, thick, cv2.LINE_AA)

    def _draw_right_panel(self, img, cmd, grip, online):
        x0 = 688
        cv2.rectangle(img, (x0 - 18, 10), (self.w - 10, self.h - 10),
                      C_PANEL, -1)
        cv2.rectangle(img, (x0 - 18, 10), (self.w - 10, self.h - 10),
                      C_PANEL2, 1)

        self._text(img, 'ROBOT ARM 6-AXIS', (x0, 46),
                   scale=0.72, thick=2, color=C_BLUE)
        self._text(img, 'OpenCV joint slider controller',
                   (x0, 70), scale=0.46, color=C_DIM)
        cv2.line(img, (x0, 84), (self.w - 30, 84), C_GRID, 1)

        # --- daftar sendi ---
        y = 110
        for i, (label, _short, lo, hi, _d) in enumerate(JOINTS):
            deg = math.degrees(cmd[i])
            frac = max(0.0, min(1.0, (deg - lo) / (hi - lo)))

            self._text(img, label, (x0, y), scale=0.44, color=C_TEXT)
            self._text(img, f'{deg:+7.1f} deg', (x0 + 208, y),
                       scale=0.48,
                       color=C_YELLOW if i in (0, 1, 2) else C_TEXT)
            bx, by, bw, bh = x0, y + 7, 300, 6
            cv2.rectangle(img, (bx, by), (bx + bw, by + bh), C_GRID, -1)
            fill = int(bw * frac)
            if fill > 0:
                cv2.rectangle(img, (bx, by), (bx + fill, by + bh),
                              C_BLUE if i < 3 else C_ORANGE, -1)
            zf = (0.0 - lo) / (hi - lo)
            cv2.line(img, (bx + int(bw * zf), by - 2),
                     (bx + int(bw * zf), by + bh + 2), C_TEXT, 1)
            y += 44

        # --- gripper ---
        gy = y + 4
        cv2.line(img, (x0, gy - 18), (self.w - 30, gy - 18), C_GRID, 1)
        pct = int(round(grip / GRIP_OPEN_M * 100))
        self._text(img, 'GRIPPER', (x0, gy + 10), scale=0.50,
                   thick=2, color=C_GREEN)
        self._text(img, f'{pct:3d} %   ({grip*1000:4.1f} mm/jari)',
                   (x0 + 112, gy + 10), scale=0.46, color=C_TEXT)
        bx, by, bw, bh = x0, gy + 18, 300, 8
        cv2.rectangle(img, (bx, by), (bx + bw, by + bh), C_GRID, -1)
        cv2.rectangle(img, (bx, by), (bx + int(bw * pct / 100.0), by + bh),
                      C_GREEN, -1)

        # --- status ---
        sy = gy + 54
        cv2.line(img, (x0, sy - 12), (self.w - 30, sy - 12), C_GRID, 1)
        self._text(img, 'PUBLISH TOPICS', (x0, sy + 4), scale=0.42, color=C_DIM)
        self._text(img, '/arm_controller/commands', (x0, sy + 26),
                   scale=0.40, color=C_TEXT)
        self._text(img, '/gripper_controller/commands', (x0, sy + 46),
                   scale=0.40, color=C_TEXT)

        dot_col = C_GREEN if online else C_RED
        cv2.circle(img, (x0 + 6, sy + 70), 6, dot_col, -1, cv2.LINE_AA)
        self._text(img, 'CONTROLLER ONLINE' if online
                   else 'WAITING FOR CONTROLLER...', (x0 + 20, sy + 76),
                   scale=0.44, color=dot_col)
        if not online:
            self._text(img, '(jalankan gazebo.launch.py)', (x0, sy + 96),
                       scale=0.38, color=C_DIM)

        # --- keys ---
        self._text(img, '[R] Reset      [Q] Quit', (x0, self.h - 20),
                   scale=0.44, color=C_DIM)

    def _draw_arm(self, img, cmd, grip):
        ox, oy = 305, 548
        scale = 270.0

        j1, j2, j3, _j4, j5, _j6 = cmd

        # judul kiri
        self._text(img, 'SIDE VIEW', (28, 38), scale=0.48, color=C_DIM)
        self._text(img, 'Kinematic preview (forward kinematics)',
                   (28, 58), scale=0.38, color=C_DIM)

        # lantai + lingkaran jangkauan
        cv2.line(img, (25, oy), (630, oy), C_GRID, 2)
        cv2.ellipse(img, (ox, oy),
                    (int(scale * (L_UPPER + L_FORE + L_WRIST)), 18),
                    0, 0, 360, C_GRID, 1)

        a2 = j2
        a3 = j2 + j3
        a5 = j2 + j3 + j5

        def pz(length, ang):
            return (ox + scale * length * math.sin(ang),
                    oy - scale * length * math.cos(ang))

        p0 = (ox, oy)
        p1 = pz(L_UPPER, a2)
        p2 = (p1[0] + scale * L_FORE * math.sin(a3),
              p1[1] - scale * L_FORE * math.cos(a3))
        p3 = (p2[0] + scale * L_WRIST * math.sin(a5),
              p2[1] - scale * L_WRIST * math.cos(a5))

        def line(a, b, color, th):
            cv2.line(img, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])),
                     color, th, cv2.LINE_AA)
            cv2.circle(img, (int(a[0]), int(a[1])), th // 2 + 1,
                       color, -1, cv2.LINE_AA)

        line(p0, p1, C_BLUE, 15)
        line(p1, p2, C_ORANGE, 11)
        line(p2, p3, C_SILVER, 7)

        for p, c in ((p0, (90, 95, 105)), (p1, C_BLUE),
                     (p2, C_ORANGE), (p3, C_SILVER)):
            cv2.circle(img, (int(p[0]), int(p[1])), 9, c, -1, cv2.LINE_AA)
            cv2.circle(img, (int(p[0]), int(p[1])), 9, C_BG, 2, cv2.LINE_AA)

        # gripper: dua jari tegak lurus arah link terakhir
        d = (math.sin(a5), -math.cos(a5))
        n = (-d[1], d[0])
        gap = 10 + grip * scale * 0.9
        for s in (+1, -1):
            root = (p3[0] + n[0] * gap * s, p3[1] + n[1] * gap * s)
            tip = (root[0] + d[0] * scale * 0.085,
                   root[1] + d[1] * scale * 0.085)
            cv2.line(img, (int(root[0]), int(root[1])),
                     (int(tip[0]), int(tip[1])), C_GREEN, 6, cv2.LINE_AA)
        cv2.line(img, (int(p3[0] - n[0] * (gap + 6)),
                       int(p3[1] - n[1] * (gap + 6))),
                 (int(p3[0] + n[0] * (gap + 6)),
                  int(p3[1] + n[1] * (gap + 6))), C_SILVER, 4, cv2.LINE_AA)

        # ---- top view base yaw ----
        cx, cy, r = 85, 420, 38
        cv2.circle(img, (cx, cy), r, C_GRID, 2, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), 3, C_DIM, -1, cv2.LINE_AA)
        ex = cx + int(r * 0.85 * math.sin(j1))
        ey = cy - int(r * 0.85 * math.cos(j1))
        cv2.arrowedLine(img, (cx, cy), (ex, ey), C_BLUE, 3,
                        cv2.LINE_AA, tipLength=0.30)
        self._text(img, 'TOP VIEW', (cx - 28, cy + r + 18),
                   scale=0.36, color=C_DIM)
        self._text(img, f'J1 {math.degrees(j1):+.0f} deg', (cx - 34, cy - r - 10),
                   scale=0.40, color=C_BLUE)

        # ---- end effector coords (FK 3D sederhana) ----
        reach = (L_UPPER * math.sin(a2) + L_FORE * math.sin(a3) +
                 L_WRIST * math.sin(a5))
        height = (L_UPPER * math.cos(a2) + L_FORE * math.cos(a3) +
                  L_WRIST * math.cos(a5))
        tipx = reach * math.cos(j1)
        tipy = reach * math.sin(j1)
        tipz = height + 0.11
        self._text(
            img,
            f'Tool XYZ   x={tipx:+.3f}   y={tipy:+.3f}   z={tipz:+.3f} m',
            (28, self.h - 16), scale=0.44, color=C_DIM)

    # ---------------------------------------------------------------- loop
    def tick(self):
        cmd, grip = self.read_joints()

        msg = Float64MultiArray()
        msg.data = [float(v) for v in cmd]
        self.arm_pub.publish(msg)

        gmsg = Float64MultiArray()
        gmsg.data = [float(grip), float(grip)]
        self.grip_pub.publish(gmsg)

        online = self.arm_pub.get_subscription_count() > 0

        img = self._blank()
        self._draw_arm(img, cmd, grip)
        self._draw_right_panel(img, cmd, grip, online)
        cv2.imshow(self.win, img)

        key = cv2.waitKey(30) & 0xFF
        if key in (ord('q'), 27):
            return False
        if key == ord('r'):
            for _, short, lo, hi, default in JOINTS:
                cv2.setTrackbarPos(short, self.win,
                                   deg_to_slider(default, lo, hi))
            cv2.setTrackbarPos('GRIP', self.win, 20)
        return True

    def shutdown(self):
        stop = Float64MultiArray()
        stop.data = [0.0] * 6
        self.arm_pub.publish(stop)
        cv2.destroyAllWindows()


def main(args=None):
    rclpy.init(args=args)
    node = ArmSliderGui()
    print('[arm_slider_gui] OpenCV window opened. Press Q or ESC to quit.')
    try:
        running = True
        while running and rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.0)
            running = node.tick()
    except KeyboardInterrupt:
        pass
    except cv2.error as exc:
        print('[arm_slider_gui] OpenCV error (no display?):', exc,
              file=sys.stderr)
    finally:
        node.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
