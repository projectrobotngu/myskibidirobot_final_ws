#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Paths
    my_robot_pkg = get_package_share_directory('my_robot_description')
    urdf_file = os.path.join(my_robot_pkg, 'urdf', 'myskibidirobot.urdf')
    
    # Đọc URDF
    with open(urdf_file, 'r') as file:
        robot_desc = file.read()
    
    # RPLIDAR parameters
    channel_type = LaunchConfiguration('channel_type', default='serial')
    serial_port = LaunchConfiguration('serial_port', default='/dev/ttyUSB0')
    serial_baudrate = LaunchConfiguration('serial_baudrate', default='256000')
    frame_id = LaunchConfiguration('frame_id', default='laser')
    inverted = LaunchConfiguration('inverted', default='false')
    angle_compensate = LaunchConfiguration('angle_compensate', default='true')
    scan_mode = LaunchConfiguration('scan_mode', default='Sensitivity')
    
    # RViz config - TẠO MỚI
    rviz_config_dir = os.path.join(my_robot_pkg, 'config', 'rplidar_robot.rviz')
    
    # Tạo RViz config nếu chưa có
    if not os.path.exists(os.path.join(my_robot_pkg, 'config')):
        os.makedirs(os.path.join(my_robot_pkg, 'config'))
    
    # Tạo config file đơn giản
    if not os.path.exists(rviz_config_dir):
        with open(rviz_config_dir, 'w') as f:
            f.write("""Panels:
  - Class: rviz_common/Displays
    Name: Displays
Visualization Manager:
  Global Options:
    Background Color: 48; 48; 48
    Fixed Frame: laser  # QUAN TRỌNG: laser, không phải base_link
    Frame Rate: 30
  Displays:
    - Class: rviz_default_plugins/RobotModel
      Name: RobotModel
      Enabled: true
      Robot Description: robot_description
    - Class: rviz_default_plugins/LaserScan
      Name: LaserScan
      Enabled: true
      Topic: /scan
  Views:
    Current:
      Class: rviz_default_plugins/Orbit
      Name: Current View
      Target Frame: base_link""")
    
    return LaunchDescription([
        # RPLIDAR Arguments
        DeclareLaunchArgument('channel_type', default_value=channel_type),
        DeclareLaunchArgument('serial_port', default_value=serial_port),
        DeclareLaunchArgument('serial_baudrate', default_value=serial_baudrate),
        DeclareLaunchArgument('frame_id', default_value=frame_id),
        DeclareLaunchArgument('inverted', default_value=inverted),
        DeclareLaunchArgument('angle_compensate', default_value=angle_compensate),
        DeclareLaunchArgument('scan_mode', default_value=scan_mode),
        
        # 1. Robot State Publisher - QUAN TRỌNG: publish URDF transforms
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{'robot_description': robot_desc}],
            output='screen'
        ),
        
        # 2. Joint State Publisher GUI
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen'
        ),
        
        # 3. RPLIDAR Node
        Node(
            package='rplidar_ros',
            executable='rplidar_node',
            name='rplidar_node',
            parameters=[{
                'channel_type': channel_type,
                'serial_port': serial_port,
                'serial_baudrate': serial_baudrate,
                'frame_id': frame_id,
                'inverted': inverted,
                'angle_compensate': angle_compensate,
                'scan_mode': scan_mode
            }],
            output='screen'
        ),
        
        # 4. Static Transform Publisher - THÊM DÒNG NÀY!
        # Nếu robot_state_publisher không publish transform từ base_link đến laser
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_transform_publisher',
            # transform từ base_link đến laser theo URDF của bạn
            arguments=['-0.0456210193942703', '0.000322842062088828', '0.2317', '0', '0', '0', 'base_link', 'laser'],
            output='screen'
        ),
        
        # 5. RViz
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_dir],
            output='screen'
        ),
    ])
