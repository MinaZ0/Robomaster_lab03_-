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

    def turn_right(self, speed, degrees=90):
        """Turns the robot clockwise (right) by specified degrees."""
        print(f"[Chassis] Turning right: {degrees} degrees at {speed} deg/s")
        return self.chassis.move(x=0, y=0, z=-degrees, v=speed)

    def turn_left(self, speed, degrees=90):
        """Turns the robot counter-clockwise (left) by specified degrees."""
        print(f"[Chassis] Turning left: {degrees} degrees at {speed} deg/s")
        return self.chassis.move(x=0, y=0, z=degrees, v=speed)

