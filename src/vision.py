import cv2

class VisionProcessor:
    """
    Class to stream camera video and run basic OpenCV image processing.
    """
    def __init__(self, ep_robot):
        self.camera = ep_robot.camera

    def start_stream(self):
        """Starts the camera video stream."""
        print("[Vision] Starting camera video stream...")
        self.camera.start_video_stream(display=False)

    def stop_stream(self):
        """Stops the camera video stream."""
        print("[Vision] Stopping camera video stream...")
        self.camera.stop_video_stream()

    def get_latest_frame(self):
        """Retrieves the latest frame from the video stream."""
        frame = self.camera.read_cv2_image(strategy="newest")
        return frame

    def process_frame(self, frame):
        """
        Placeholder method for OpenCV frame processing.
        e.g., Line tracking, marker detection, etc.
        """
        if frame is None:
            return None
        
        # Example processing: Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return gray
