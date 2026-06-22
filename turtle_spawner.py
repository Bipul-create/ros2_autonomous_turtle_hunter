#!/usr/bin/env python3
import rclpy
from rclpy.node import Node 
from turtlesim.srv import Spawn, Kill
from my_robot_interfaces.msg import TurtleArray, Turtle
from my_robot_interfaces.srv import CatchTurtle
import random

class TurtleSpawnerNode(Node):     

    def __init__(self):
        super().__init__("turtle_spawner")
        self.counter_ = 1
        self.alive_turtles_ = []
        self.spawn_client_ = self.create_client(Spawn, "spawn")
        self.alive_turtles_publisher_ = self.create_publisher(TurtleArray, "alive_turtles", 10)
        self.spawn_client_timer_ = self.create_timer(1.3, self.spawn_turtle)
        self.alive_turtles_publisher_timer_ = self.create_timer(0.5, self.publish_alive_turtles)
        self.catch_turtle_server_ = self.create_service(CatchTurtle, "catch_turtle",
                                                        self.callback_catch_turtle)
        self.kill_client_ = self.create_client(Kill, "kill")


    def spawn_turtle(self):
        while not self.spawn_client_.wait_for_service(1.0):
            self.get_logger().warn("Waiting for turtlesim server...")
        request = Spawn.Request()
        request.x = random.uniform(0.0,11.0)
        request.y = random.uniform(0.0,11.0)
        request.theta = random.uniform(1.0,3.14)
        request.name = "turtle_" + str(self.counter_)
        self.counter_ += 1

        future = self.spawn_client_.call_async(request)
        future.add_done_callback(lambda future, name=request.name, x=request.x, y=request.y:
                                 self.callback_spawn(future, name, x, y))

    def callback_spawn(self, future, name, x, y):
        response = future.result()
        msg = Turtle()
        msg.name = name
        msg.x = x
        msg.y = y
        self.alive_turtles_.append(msg)


    def publish_alive_turtles(self):
        msg = TurtleArray()
        msg.alive_turtles = self.alive_turtles_
        self.alive_turtles_publisher_.publish(msg)


    def callback_catch_turtle(self, request, response):
        while not self.kill_client_.wait_for_service(1.0):
            self.get_logger().warn("waiting for Turtesim server...")
        kill_req = Kill.Request()
        kill_req.name = request.name
        future = self.kill_client_.call_async(kill_req)
        future.add_done_callback(lambda future, name=request.name:
                                 self.callback_kill_response(future, name))
        response.success = True
        return response

    def callback_kill_response(self, future, name):
        future.result()
        for t in self.alive_turtles_:
            if t.name == name:
                self.alive_turtles_.remove(t)
                break

def main(args=None):
    rclpy.init(args=args)
    node = TurtleSpawnerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()