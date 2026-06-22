#!/usr/bin/env python3
import rclpy
from rclpy.node import Node 
from turtlesim.msg import Pose
from my_robot_interfaces.msg import Turtle, TurtleArray
import math
from geometry_msgs.msg import Twist
from my_robot_interfaces.srv import CatchTurtle

class TurtleControllerNode(Node):      

    def __init__(self):
        super().__init__("turtle_controller")
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0
        self.dist = 0.0
        self.target_turtle = None 
        self.pose_subscriber_ = self.create_subscription(Pose, "turtle1/pose", 
                                                         self.callback_turtle_pose, 10)
        self.target_turtle_subscriber_ = self.create_subscription(TurtleArray, "alive_turtles",
                                                        self.callback_alive_turtles, 10)
        self.vel_publisher_ = self.create_publisher(Twist, "turtle1/cmd_vel", 10)
        self.control_loop_timer_ = self.create_timer(0.01, self.control_loop)
        self.catch_turtle_client_ = self.create_client(CatchTurtle, "catch_turtle")


    def callback_turtle_pose(self, msg: Pose):
           self.x = msg.x
           self.y = msg.y
           self.theta = msg.theta


    def callback_alive_turtles(self, msg: TurtleArray):
         if len(msg.alive_turtles) > 0 and self.target_turtle is None:
              self.target_turtle = msg.alive_turtles[0]
              self.get_logger().info(f"Target locked: {msg.alive_turtles[0]}")


    def control_loop(self):
        if self.target_turtle is None:
            return
        target_x = self.target_turtle.x
        target_y = self.target_turtle.y
        dist_x = target_x - self.x
        dist_y = target_y - self.y
        self.dist = math.sqrt(dist_x**2 + dist_y**2)
        goal_theta = math.atan2(dist_y, dist_x)
        self.angle_to_turn = goal_theta - self.theta
        if self.angle_to_turn > math.pi:
            self.angle_to_turn -= 2 * math.pi
        elif self.angle_to_turn < -math.pi:
             self.angle_to_turn += 2*math.pi
        self.turtle_vel()


    def turtle_vel(self):
        cmd = Twist()
        if self.dist > 0.5:
            if abs(self.angle_to_turn) > 0.6:
                cmd.linear.x = 1.0 * self.dist
                cmd.angular.z = 6.0 * self.angle_to_turn
            else:
                cmd.linear.x = 2.0 * self.dist
                cmd.angular.z = 6.0 * self.angle_to_turn
        else:
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0
            while not self.catch_turtle_client_.wait_for_service(1.0):
                self.get_logger().warn("waiting for turtle controller server...")
            request = CatchTurtle.Request()
            request.name = self.target_turtle.name
            future = self.catch_turtle_client_.call_async(request)
            future.add_done_callback(self.callback_catch_turtle_response)
            self.target_turtle = None
        self.vel_publisher_.publish(cmd)


    def callback_catch_turtle_response(self,future):
        response = future.result()
        if response.success:
            self.get_logger().info("target destroyed, spawner ne turtle ko mita diya")
            self.target_turtle = None

        
def main(args=None):
    rclpy.init(args=args)
    node = TurtleControllerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()