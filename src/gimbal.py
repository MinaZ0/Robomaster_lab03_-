class GimbalController:
    """
    Class to control the RoboMaster gimbal (yaw/pitch movement).
    """
    def __init__(self, ep_robot):
        self.gimbal = ep_robot.gimbal

    def set_angles(self, pitch_angle, yaw_angle, pitch_speed, yaw_speed):
        """
        Sets the absolute angles of the gimbal.
        """
        print(f"[Gimbal] Setting angles - Pitch: {pitch_angle} deg at {pitch_speed} deg/s, Yaw: {yaw_angle} deg at {yaw_speed} deg/s")
        return self.gimbal.moveto(pitch=pitch_angle, yaw=yaw_angle, pitch_speed=pitch_speed, yaw_speed=yaw_speed)

    def rotate_relative(self, pitch_delta=0, yaw_delta=0, pitch_speed=50, yaw_speed=50):
        """
        Rotates the gimbal relative to its current orientation.
        """
        print(f"[Gimbal] Relative rotation - Pitch delta: {pitch_delta} deg, Yaw delta: {yaw_delta} deg")
        return self.gimbal.move(pitch=pitch_delta, yaw=yaw_delta, pitch_speed=pitch_speed, yaw_speed=yaw_speed)
