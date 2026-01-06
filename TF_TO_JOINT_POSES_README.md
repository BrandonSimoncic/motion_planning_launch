# TF to Joint Poses Converter

This Python script converts ROS2 `/tf` topic transforms into 6 individual joint pose topics in geometry_msgs/Pose format.

## Overview

The script subscribes to the `/tf` topic and extracts the transforms for each of the 6 joints of a 6-DOF robot arm:
- `j1`: Base rotation (revolute)
- `j2`: Shoulder rotation (revolute)
- `j3`: Elbow rotation (revolute)
- `j4`: Wrist pitch (revolute)
- `j5`: Wrist roll (revolute)
- `j6`: Wrist yaw (revolute)

## Published Topics

The script publishes the following topics:
- `/joint_poses/j1` - geometry_msgs/Pose
- `/joint_poses/j2` - geometry_msgs/Pose
- `/joint_poses/j3` - geometry_msgs/Pose
- `/joint_poses/j4` - geometry_msgs/Pose
- `/joint_poses/j5` - geometry_msgs/Pose
- `/joint_poses/j6` - geometry_msgs/Pose

## Subscribed Topics

- `/tf` - tf2_msgs/TFMessage

## Usage

### Method 1: Direct Python execution

```bash
# Make the script executable
chmod +x tf_to_joint_poses.py

# Run the script
python3 tf_to_joint_poses.py
```

### Method 2: Using the launch file

```bash
# Launch using the provided launch file
ros2 launch path_planner tf_to_joint_poses.launch.py
```

### Method 3: With custom publish rate

```bash
ros2 launch path_planner tf_to_joint_poses.launch.py publish_rate:=20.0
```

## Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install rclpy geometry_msgs tf2_ros numpy
```

## Requirements

- ROS2 (tested with Humble)
- Python 3.8+
- The robot must be publishing transforms to the `/tf` topic
- The robot must have the following links defined in the TF tree:
  - `base_link`
  - `l1`, `l2`, `l3`, `l4`, `l5`, `l6`

## How it works

1. The script creates a TF2 listener to subscribe to the `/tf` topic
2. Every 0.1 seconds (10 Hz), it looks up the transform from `base_link` to each joint link
3. It converts each transform into a geometry_msgs/Pose message
4. It publishes each pose to its respective topic

## Troubleshooting

- **"Could not get transform" warnings**: This usually means the robot is not publishing transforms or the link names don't match. Check that your robot is publishing to `/tf` and that the link names in the script match your robot's URDF.

- **No messages published**: Ensure that:
  - The robot is running and publishing transforms
  - The `/tf` topic is being published
  - The link names in the script match your robot's configuration

## Customization

To modify the script for a different robot:

1. Update the `joint_links` dictionary in the `__init__` method to match your robot's link names
2. Adjust the joint names and topic names as needed
3. Modify the publish rate by changing the timer period in the `__init__` method

## Example Output

When running, you should see output like:
```
[INFO] [tf_to_joint_poses]: TF to Joint Poses node initialized
[INFO] [tf_to_joint_poses]: Publishing j1 poses to /joint_poses/j1
[INFO] [tf_to_joint_poses]: Publishing j2 poses to /joint_poses/j2
...
```

You can verify the topics are being published with:
```bash
ros2 topic list | grep joint_poses
ros2 topic echo /joint_poses/j1
``` 