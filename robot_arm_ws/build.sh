#!/usr/bin/env bash
# ---------------------------------------------------------------------------
#  Build the robot_arm_6axis package
# ---------------------------------------------------------------------------
set -e

WS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$WS_DIR"

# ROS 2 Jazzy
if [ -f /opt/ros/jazzy/setup.bash ]; then
  # shellcheck disable=SC1091
  source /opt/ros/jazzy/setup.bash
else
  echo "ERROR: /opt/ros/jazzy/setup.bash not found. Is ROS 2 Jazzy installed?"
  exit 1
fi

echo ">>> Building robot_arm_6axis ..."
colcon build --packages-select robot_arm_6axis --symlink-install

echo ""
echo ">>> Build finished."
echo "    Run the simulation with:  ./run.sh"
