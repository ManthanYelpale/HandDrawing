import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import cv2
import os
import time

class HandTracker:
    """
    Wrapper for MediaPipe Hands using the new Tasks API.
    """
    def __init__(self, model_path=r'src\models\hand_landmarker.task'):
        # Normalize path
        model_path = os.path.abspath(model_path)
        
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self.start_time = time.time()

    def find_hands(self, frame_rgb):
        """
        Processes an RGB frame and returns the results.
        """
        # Convert numpy array to mp.Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        
        # Calculate timestamp in ms
        # Must be monotonically increasing
        timestamp_ms = int((time.time() - self.start_time) * 1000)
        
        # Detect
        detection_result = self.landmarker.detect_for_video(mp_image, timestamp_ms)
        return detection_result

    def draw_landmarks(self, frame_bgr, result):
        """
        Draws landmarks on the frame (in BGR) for visualization.
        """
        if not result.hand_landmarks:
            return frame_bgr
            
        # Draw manually since drawing_utils might be missing/incompatible
        h, w, _ = frame_bgr.shape
        
        for hand_landmarks in result.hand_landmarks:
            # Connect the dots
            CONNECTIONS = [
                (0,1), (1,2), (2,3), (3,4), # Thumb
                (0,5), (5,6), (6,7), (7,8), # Index
                (0,9), (9,10), (10,11), (11,12), # Middle
                (0,13), (13,14), (14,15), (15,16), # Ring
                (0,17), (17,18), (18,19), (19,20) # Pinky
            ]
            
            # Draw lines
            for start_idx, end_idx in CONNECTIONS:
                 start = hand_landmarks[start_idx]
                 end = hand_landmarks[end_idx]
                 sx, sy = int(start.x * w), int(start.y * h)
                 ex, ey = int(end.x * w), int(end.y * h)
                 cv2.line(frame_bgr, (sx, sy), (ex, ey), (200, 200, 200), 2)

            # Draw points
            for landmark in hand_landmarks:
               cx, cy = int(landmark.x * w), int(landmark.y * h)
               cv2.circle(frame_bgr, (cx, cy), 5, (0, 0, 255), -1)
               
        return frame_bgr

