import cv2

class VideoSource:
    """
    Wrapper for OpenCV VideoCapture to handle camera input.
    """
    def __init__(self, source_index=0, width=1280, height=720):
        self.cap = cv2.VideoCapture(source_index)
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        # Check if camera opened successfully
        if not self.cap.isOpened():
            raise ValueError(f"Could not open video source {source_index}")
            
    def get_frame(self):
        """
        Reads a frame from the camera, flips it for mirror effect, and converts to RGB.
        Returns:
            processed_frame (RGB for processing), raw_frame (BGR for display logic if needed)
        """
        success, frame = self.cap.read()
        if not success:
            return None, None
        
        # Flip the frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
            
        # Convert to RGB for MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        return frame_rgb, frame

    def release(self):
        if self.cap.isOpened():
            self.cap.release()
