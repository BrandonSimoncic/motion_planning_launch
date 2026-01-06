#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose, Point, Quaternion
from tf2_ros import TransformListener, Buffer
from tf2_ros.transform_broadcaster import TransformBroadcaster
import numpy as np
from math import pi

class TFToJointPoses(Node):
    """
    Node that converts /tf topic transforms into 6 joint pose topics.
    Each joint pose is published as a geometry_msgs/Pose message.
    """
    
    def __init__(self):
        super().__init__("tf_to_joint_poses")
        
        # Initialize TF2 buffer and listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # Initialize publishers for each joint pose
        self.joint_publishers = {}
        joint_names = ["j1", "j2", "j3", "j4", "j5", "j6"]
        
        for joint_name in joint_names:
            topic_name = f"/joint_poses/{joint_name}"
            self.joint_publishers[joint_name] = self.create_publisher(
                Pose, topic_name, 10
            )
            self.get_logger().info(f"Publishing {joint_name} poses to {topic_name}")
        
        # Create timer for periodic transform lookup
        self.timer = self.create_timer(0.1, self.timer_callback)  # 10 Hz
        
        # Define the link names for each joint
        self.joint_links = {
            "j1": "l1",      # Base link
            "j2": "l2",      # Shoulder link  
            "j3": "l3",      # Upper arm link
            "j4": "l4",      # Forearm link
            "j5": "l5",      # Wrist 1 link
            "j6": "l6"       # Wrist 2 link
        }
        
        self.get_logger().info("TF to Joint Poses node initialized")
    
    def timer_callback(self):
        """
        Timer callback that looks up transforms for each joint and publishes poses.
        """
        try:
            for joint_name, link_name in self.joint_links.items():
                # Try to get transform from base_link to the joint link
                try:
                    transform = self.tf_buffer.lookup_transform(
                        "base_link", link_name, rclpy.time.Time()
                    )
                    
                    # Create pose message from transform
                    pose = Pose()
                    pose.position.x = transform.transform.translation.x
                    pose.position.y = transform.transform.translation.y
                    pose.position.z = transform.transform.translation.z
                    pose.orientation.x = transform.transform.rotation.x
                    pose.orientation.y = transform.transform.rotation.y
                    pose.orientation.z = transform.transform.rotation.z
                    pose.orientation.w = transform.transform.rotation.w
                    
                    # Publish the pose
                    self.joint_publishers[joint_name].publish(pose)
                    
                except Exception as e:
                    self.get_logger().warn(f"Could not get transform for {joint_name}: {str(e)}")
                    
        except Exception as e:
            self.get_logger().error(f"Error in timer callback: {str(e)}")

def main(args=None):
    rclpy.init(args=args)
    
    node = TFToJointPoses()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main() 