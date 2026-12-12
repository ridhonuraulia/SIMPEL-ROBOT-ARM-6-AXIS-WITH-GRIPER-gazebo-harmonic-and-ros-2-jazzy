cmake_minimum_required(VERSION 3.16)
project(robot_arm_6axis)

find_package(ament_cmake REQUIRED)

# ---------------------------------------------------------------------------
#  Install model, configuration, worlds, launch files and RViz config
# ---------------------------------------------------------------------------
install(DIRECTORY
  urdf
  config
  worlds
  launch
  rviz
  DESTINATION share/${PROJECT_NAME}
)

# ---------------------------------------------------------------------------
#  Install the Python GUI / tools
# ---------------------------------------------------------------------------
install(PROGRAMS
  scripts/arm_slider_gui.py
  DESTINATION lib/${PROJECT_NAME}
)

# ---------------------------------------------------------------------------
#  Tests (linting only, optional)
# ---------------------------------------------------------------------------
if(BUILD_TESTING)
  find_package(ament_lint_auto QUIET)
  if(ament_lint_auto_FOUND)
    ament_lint_auto_find_test_dependencies()
  endif()
endif()

ament_package()
