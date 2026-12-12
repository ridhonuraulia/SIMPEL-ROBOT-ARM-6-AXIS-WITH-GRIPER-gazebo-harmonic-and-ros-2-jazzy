#!/usr/bin/env python3
"""
Launch the 6-axis robot arm in Gazebo Harmonic + ros2_control,
and (optionally) the OpenCV slider control GUI.

Usage:
  ros2 launch robot_arm_6axis gazebo.launch.py
  ros2 launch robot_arm_6axis gazebo.launch.py gui:=false
  ros2 launch robot_arm_6axis gazebo.launch.py world:=/path/to/world.sdf
"""

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    RegisterEventHandler,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

PKG = 'robot_arm_6axis'


def generate_launch_description():
    pkg_share = get_package_share_directory(PKG)

    default_world = os.path.join(pkg_share, 'worlds', 'arm_world.sdf')
    xacro_file = os.path.join(pkg_share, 'urdf', 'robot_arm_6axis.urdf.xacro')

    use_sim_time = LaunchConfiguration('use_sim_time')
    gui = LaunchConfiguration('gui')
    world = LaunchConfiguration('world')
    headless = LaunchConfiguration('headless')

    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='true',
        description='Use Gazebo simulation clock')

    declare_gui = DeclareLaunchArgument(
        'gui', default_value='true',
        description='Also start the OpenCV slider control GUI')

    declare_world = DeclareLaunchArgument(
        'world', default_value=default_world,
        description='Absolute path to the Gazebo world .sdf file')

    declare_headless = DeclareLaunchArgument(
        'headless', default_value='false',
        description='Run Gazebo server only (no GUI window)')

    # ---------------- Robot description ----------------
    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str,
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': robot_description,
        }],
    )

    # ---------------- Gazebo Harmonic ----------------
    server_only = PythonExpression(
        ["' -s ' if '", headless, "' == 'true' else ' '"])

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch', 'gz_sim.launch.py')),
        launch_arguments={
            'gz_args': ['-r -v 3 ', server_only, world],
            'on_exit_shutdown': 'true',
        }.items(),
    )

    # Bridge Gazebo clock -> ROS 2 /clock
    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='clock_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen',
    )

    # ---------------- Spawn robot ----------------
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        name='spawn_robot_arm',
        arguments=[
            '-name', PKG,
            '-topic', 'robot_description',
            '-x', '0.0', '-y', '0.0', '-z', '0.0',
        ],
        output='screen',
    )

    # ---------------- Controllers ----------------
    def spawner(name, extra_args=None):
        args = [name, '--controller-manager', '/controller_manager']
        if extra_args:
            args += extra_args
        return Node(
            package='controller_manager',
            executable='spawner',
            name='spawner_' + name,
            arguments=args,
            output='screen',
        )

    load_jsb = spawner('joint_state_broadcaster')
    load_arm = spawner('arm_controller')
    load_gripper = spawner('gripper_controller')

    # Start controllers a moment AFTER the model has been spawned so that
    # gz_ros2_control's controller_manager is already alive.
    start_controllers = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_entity,
            on_exit=[
                TimerAction(period=3.0, actions=[load_jsb]),
                TimerAction(period=5.0, actions=[load_arm, load_gripper]),
            ],
        )
    )

    # ---------------- OpenCV slider GUI ----------------
    control_gui = Node(
        package=PKG,
        executable='arm_slider_gui.py',
        name='arm_slider_gui',
        output='screen',
        condition=IfCondition(gui),
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_gui,
        declare_world,
        declare_headless,
        gz_sim,
        clock_bridge,
        robot_state_publisher,
        spawn_entity,
        start_controllers,
        control_gui,
    ])
