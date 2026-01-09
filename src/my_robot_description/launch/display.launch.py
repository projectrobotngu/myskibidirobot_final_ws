from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_path = get_package_share_directory('my_robot_description')
    urdf_file = os.path.join(pkg_path, 'urdf', 'myskibidirobot.urdf')
    
    # Đọc file URDF
    with open(urdf_file, 'r') as file:
        robot_desc = file.read()

    # Node 1: Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': robot_desc,
            'use_sim_time': False
        }],
        output='screen'
    )

    # Node 2: Joint State Publisher GUI (cho phép điều khiển các joint)
    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen'
    )

    # Node 3: Joint State Publisher (cho static transforms)
    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{
            'source_list': ['joint_states']  # Nghe từ GUI
        }],
        output='screen'
    )

    # Node 4: RViz2
    rviz_config_file = os.path.join(pkg_path, 'config', 'robot_config.rviz')
    
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file] if os.path.exists(rviz_config_file) else [],
        output='screen'
    )

    return LaunchDescription([
        joint_state_publisher,
        joint_state_publisher_gui,
        robot_state_publisher,
        rviz
    ])
