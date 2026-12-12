#!/usr/bin/env bash
# ---------------------------------------------------------------------------
#  Launch Gazebo Harmonic + the OpenCV slider controller
#
#  Usage:
#    ./run.sh                  # Gazebo GUI + OpenCV slider GUI
#    ./run.sh gui:=false       # Gazebo GUI only
#    ./run.sh headless:=true   # no Gazebo window (server only)
# ---------------------------------------------------------------------------
set -e

WS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$WS_DIR"

# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash

if [ ! -f "$WS_DIR/install/setup.bash" ]; then
  echo "Workspace not built yet. Running ./build.sh first ..."
  "$WS_DIR/build.sh"
fi

# shellcheck disable=SC1091
source "$WS_DIR/install/setup.bash"

exec ros2 launch robot_arm_6axis gazebo.launch.py "$@"
