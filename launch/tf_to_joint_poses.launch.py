#!/usr/bin/env python3
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    ld = LaunchDescription()

    poser_node = Node(
            package='motion_planning_launch',
            executable='tf_to_joint_poses'
        )
    ld.add_action(poser_node)
    return ld