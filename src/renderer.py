import cv2
import numpy as np
from src.ui_manager import UIManager

class Renderer:
    """
    Composes the final output frame.
    """
    def __init__(self):
        pass

    def compose(self, video_frame, canvas, ui_state, ui_manager=None):
        """
        Merges UI elements onto the Whiteboard canvas. 
        Video frame is used ONLY for the cursor/hand skeleton, not background.
        """
        # Start with the White Canvas
        final_frame = canvas.copy()
        
        # Draw UI
        if ui_manager:
            ui_manager.draw_interface(final_frame)
            
        # Draw Cursor / Hand Skeleton
        # We need to visualize the hand position on the white canvas so the user knows where they are
        cursor_pos = ui_state.get('cursor_pos')
        state = ui_state.get('state')
        
        # Draw Cursor
        if cursor_pos:
            color = (0, 255, 0) if state == "DRAW" else (100, 100, 100) # Green or Gray
            radius = 10 if state == "DRAW" else 8
            
            # Draw a crosshair or circle for precision
            cv2.circle(final_frame, cursor_pos, radius, color, -1)
            cv2.circle(final_frame, cursor_pos, radius + 5, (200, 200, 200), 1)

        # Draw Status Text
        cv2.putText(final_frame, f"Mode: {state}", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (50, 50, 50), 2)
        
        return final_frame

    def draw_ui(self, frame, ui_data):
        cursor_pos = ui_data.get('cursor_pos')
        state = ui_data.get('state')
        
        # Draw Cursor
        if cursor_pos:
            color = (0, 255, 0) if state == "DRAW" else (0, 255, 255)
            radius = 10 if state == "DRAW" else 8
            if state == "CLEAR":
                color = (0, 0, 255)
                radius = 15
                
            cv2.circle(frame, cursor_pos, radius, color, -1)
            
        # Draw Status Text
        cv2.putText(frame, f"Mode: {state}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
