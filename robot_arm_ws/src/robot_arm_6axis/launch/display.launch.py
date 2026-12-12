#!/usr/bin/env python3
"""
Visualise the robot arm in RViz2 with a GUI joint-state slider panel
(no Gazebo / no ros2_control required). Handy for checking the URDF.

Usage:
  ros2 launch robot_arm_6axis display.launch.py
"""

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

PKG = 'robot_arm_6axis'


def generate_launch_description():
    pkg_share = get_package_share_directory(PKG)
    xacro_file = os.path.join(pkg_share, 'urdf', 'robot_arm_6axis.urdf.xacro')
    rviz_file = os.path.join(pkg_share, 'rviz', 'arm.rviz')

    use_gui = LaunchConfiguration('use_gui')
    use_rviz = LaunchConfiguration('use_rviz')

    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]), value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument('use_gui', default_value='true'),
        DeclareLaunchArgument('use_rviz', default_value='true'),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            condition=IfCondition(use_gui),
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_file],
            condition=IfCondition(use_rviz),
            output='screen',
        ),
    ])
