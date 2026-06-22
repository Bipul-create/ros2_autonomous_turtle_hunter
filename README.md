# ros2_autonomous_turtle_hunter

An autonomous target-tracking and hunting application built using ROS2. The system dynamically spawns target turtles, calculates optimal paths, and commands a hunter turtle to chase and catch them sequentially.

Key features
* Autonomous Target Tracking: Real-time distance and angle calculations for precise hunting.
* Dynamic spawner: Automatically spawns new target turtles at random coordinates.
* Custom ROS2 Interfaces: Implements custom messages ('Turtle.msg', 'TurtleArray.msg') and services ('CatchTurtle.srv') for optimized node  communication.
* Proportional Control (P-Controller): Smooth linear and angular velocity based on distance to the target.

Project structures
* 'turtle_controller.py': The main hunter node that controls movement and handles catching logic.
* 'turtle_spawner.py': Managing spawning, tracking alive turtles and service calls.
* 'ros2_turtle_hunter.launch.xml': Launches all nodes together seamlessly.

Tech Stack
* OS: Ubuntu
* Framework: ROS2
* Language: Python
* Simulator: Turtlesim
