from launch import LaunchDescription
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, TimerAction
import os
import launch_ros.descriptions
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # Get the package share directory
    pkg_share = FindPackageShare('kinematics')
    
    # Paths to the files
    urdf_file = PathJoinSubstitution([pkg_share, 'urdf', '6dof.urdf.xacro'])
    rviz_config_file = PathJoinSubstitution([pkg_share, 'config', '6dof.rviz'])

    # Create the LaunchDescription
    ld = LaunchDescription()

    # Declare arguments for configuration files
    ld.add_action(
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation (Gazebo) clock if true'
        )
    )

    # Process the URDF file using xacro
    robot_description_content = Command(
        ['xacro ', urdf_file]
    )

    # Create robot control node
    robot_control_node = Node(
        package='kinematics',
        executable='kinematics',
        name='kinematics_node',
        output='screen',
        parameters=[{
            'robot_description': robot_description_content,
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'control_rate': 100.0,
            'pid_gains': [2.0, 0.1, 0.05],
            'trajectory_duration': 2.0
        }]
    )
    # Create robot control node
    path_planning_node = Node(
        package='path_planning',
        executable='path_planning',
        name='path_planning_node',
        output='screen'
    )
    sim_trajectory_node = Node(
        package='sim_trajectory',
        executable='sim_trajectory',
        name='sim_trajectory_node',
        output='screen'
    )

    # Create robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description_content,
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }]
    )

    # Create joint state publisher GUI for manual control
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        parameters=[{
            'robot_description': robot_description_content,
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }],
    )

    # Create RViz2 for visualization
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim_time')
        }],
        arguments=['-d', rviz_config_file]
    )
    # Create TF to Joint Poses node
    poser_node = Node(
            package='motion_planning_launch',
            executable='tf_to_joint_poses'
        )
    
    # Add nodes to the LaunchDescription
    ld.add_action(poser_node)
    ld.add_action(sim_trajectory_node)
    ld.add_action(path_planning_node)
    ld.add_action(robot_control_node)
    
    ld.add_action(robot_state_publisher)
    ld.add_action(joint_state_publisher_gui_node)
    ld.add_action(rviz2)

    return ld