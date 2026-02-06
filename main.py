import cv2
from src.video_source import VideoSource
from src.hand_tracker import HandTracker
from src.gesture_engine import GestureEngine
from src.drawing_engine import DrawingEngine
from src.renderer import Renderer
from src.ui_manager import UIManager

def main():
    # Configuration
    WIDTH = 1280
    HEIGHT = 720
    
    # Initialize Pipelines
    try:
        video_source = VideoSource(source_index=0, width=WIDTH, height=HEIGHT)
    except Exception as e:
        print(f"Error initializing camera: {e}")
        return

    tracker = HandTracker()
    gesture_engine = GestureEngine()
    drawing_engine = DrawingEngine(width=WIDTH, height=HEIGHT)
    renderer = Renderer()
    ui_manager = UIManager(width=WIDTH)

    print("System Initialized. Press 'q' to quit.")
    print("Gestures: Pinch to DRAW/SELECT, Open Palm to CLEAR.")

    while True:
        # 1. Vision Pipeline
        frame_rgb, frame_bgr = video_source.get_frame()
        if frame_rgb is None:
            break

        # 2. Hand Tracking Pipeline
        results = tracker.find_hands(frame_rgb)
        
        # Default state
        current_state = GestureEngine.STATE_HOVER
        cursor_pos = None

        if results.hand_landmarks:
            # Assume single hand for MVP
            hand_landmarks = results.hand_landmarks[0]
            
            # 3. Gesture Control Pipeline
            current_state = gesture_engine.determine_state(hand_landmarks)
            
            # Coordinate Mapping (Normalized -> Screen)
            # Use Centroid of Pinch (Midpoint between Thumb and Index) as cursor
            index_tip = hand_landmarks[8]
            thumb_tip = hand_landmarks[4]
            h, w, c = frame_bgr.shape
            
            cx = (index_tip.x + thumb_tip.x) / 2
            cy = (index_tip.y + thumb_tip.y) / 2
            
            cursor_pos = (int(cx * w), int(cy * h))
            
            # --- UI Interaction Logic ---
            if current_state == GestureEngine.STATE_DRAW:
                # Check for UI Click
                action = ui_manager.check_interaction(cursor_pos)
                
                if action:
                    # Clicked on UI
                    if action == "CLEAR":
                        drawing_engine.clear_canvas()
                    else:
                        ui_manager.set_selected(action)
                        new_color = ui_manager.get_active_color()
                        drawing_engine.set_color(new_color)
                        
                    # Don't draw when interacting with UI
                    current_state = GestureEngine.STATE_HOVER
                elif cursor_pos[1] < UIManager.HEADER_HEIGHT:
                    # In Header area but not on button -> Hover
                    current_state = GestureEngine.STATE_HOVER
            
            # Debug: Draw MediaPipe Landmarks
            tracker.draw_landmarks(frame_bgr, results)
            
        # 4. Drawing / Stroke Pipeline
        smoothed_pos = drawing_engine.update_position(cursor_pos, current_state)
        
        # 5. Rendering Pipeline
        # Get the canvas with strokes
        canvas = drawing_engine.get_canvas()
        
        # UI Status Data
        ui_data = {
            'state': current_state,
            'cursor_pos': smoothed_pos
        }
        
        final_frame = renderer.compose(frame_bgr, canvas, ui_data, ui_manager)
        
        # Display
        cv2.imshow("Hand Drawing System", final_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video_source.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
