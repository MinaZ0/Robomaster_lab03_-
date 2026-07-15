class ChassisController:
    """
    Class to control the Mecanum wheels chassis (forward, backward, sliding sideways).
    Wraps the RoboMaster SDK chassis object with custom helper functions.
    """
    def __init__(self, ep_robot):
        self.chassis = ep_robot.chassis

    def move_forward(self, speed, distance):
        """Moves the robot forward by a specified distance in meters."""
        print(f"[Chassis] Moving forward: {distance}m at {speed} m/s")
        return self.chassis.move(x=distance, y=0, z=0, v=speed)

    def move_backward(self, speed, distance):
        """Moves the robot backward by a specified distance in meters."""
        print(f"[Chassis] Moving backward: {distance}m at {speed} m/s")
        return self.chassis.move(x=-distance, y=0, z=0, v=speed)

    def slide_left(self, speed, distance):
        """Slides the robot to the left by a specified distance in meters."""
        print(f"[Chassis] Sliding left: {distance}m at {speed} m/s")
        return self.chassis.move(x=0, y=-distance, z=0, v=speed)

    def slide_right(self, speed, distance):
        """Slides the robot to the right by a specified distance in meters."""
        print(f"[Chassis] Sliding right: {distance}m at {speed} m/s")
        return self.chassis.move(x=0, y=distance, z=0, v=speed)
