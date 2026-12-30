#!/usr/bin/env python3
"""Safety relay: /hud/cmd_vel -> /cmd_vel, with speed limits and a stop if the HUD goes quiet."""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class HudRelay(Node):
    def __init__(self):
        super().__init__('hud_relay')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 1)
        self.create_subscription(Twist, '/hud/cmd_vel', self.on_cmd, 1)
        self.last = None
        self.create_timer(0.1, self.watchdog)

    def on_cmd(self, msg):
        msg.linear.x = max(-0.5, min(0.5, msg.linear.x))
        msg.angular.z = max(-1.2, min(1.2, msg.angular.z))
        self.last = self.get_clock().now()
        self.pub.publish(msg)

    def watchdog(self):
        if self.last and (self.get_clock().now() - self.last).nanoseconds > 4e8:
            self.pub.publish(Twist())  # all zeros
            self.last = None


rclpy.init()
rclpy.spin(HudRelay())
