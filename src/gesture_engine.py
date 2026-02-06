from utils.geometry import calculate_distance

class GestureEngine:
    """
    Determines the current state of interaction based on hand landmarks.
    States: DRAW, HOVER, CLEAR
    """
    STATE_HOVER = "HOVER"
    STATE_DRAW = "DRAW"
    STATE_CLEAR = "CLEAR"

    def __init__(self, pinch_start_threshold=0.05, pinch_end_threshold=0.12):
        self.pinch_start_threshold = pinch_start_threshold
        self.pinch_end_threshold = pinch_end_threshold
        self.is_drawing = False

    def determine_state(self, landmarks):
        """
        Analyzes landmarks to determine gesture.
        Landmarks: List of normalized (x, y, z) coordinates.
        Uses Scale-Invariant Thresholds.
        """
        if not landmarks:
            self.is_drawing = False
            return self.STATE_HOVER

        # MediaPipe Landmark Indices:
        # 4: Thumb Tip
        # 8: Index Tip
        # 0: Wrist
        # 9: Middle Finger MCP (Metacarpophalangeal joint) - Good reference for hand size

        thumb_tip = (landmarks[4].x, landmarks[4].y)
        index_tip = (landmarks[8].x, landmarks[8].y)
        wrist = (landmarks[0].x, landmarks[0].y)
        middle_mcp = (landmarks[9].x, landmarks[9].y)
        
        # Calculate Hand Scale (Reference distance)
        hand_scale = calculate_distance(wrist, middle_mcp)
        
        # Avoid division by zero or super far hands
        if hand_scale < 0.01:
            hand_scale = 0.01
            
        pinch_dist = calculate_distance(thumb_tip, index_tip)
        
        # Dynamic Thresholds
        # Start Drawing: Pinch is < 25% of Hand Scale (Easier to start)
        # Stop Drawing: Pinch is > 35% of Hand Scale (Easier to stop)
        start_threshold = hand_scale * 0.25
        end_threshold = hand_scale * 0.35
        
        # Check for CLEAR first: All 5 fingers open
        if self._is_hand_open(landmarks):
             self.is_drawing = False
             return self.STATE_CLEAR

        # Hysteresis Logic for DRAW
        if self.is_drawing:
            # Currently drawing, check if we should STOP
            if pinch_dist > end_threshold:
                self.is_drawing = False
                return self.STATE_HOVER
            else:
                return self.STATE_DRAW
        else:
            # Not drawing, check if we should START
            if pinch_dist < start_threshold:
                self.is_drawing = True
                return self.STATE_DRAW
            else:
                return self.STATE_HOVER

    def _is_hand_open(self, landmarks):
        """
        Checks if the hand is in an open palm state.
        """
        # Check if tips are higher than PIP joints (assuming hand is upright)
        # Or simpler: Check if fingers are extended relative to the palm center/wrist.
        # A common heuristic: Tip of finger is farther from wrist than PIP joint.
        
        # Indices:
        # Thumb: 4 (Tip), 2 (MCP) -- Thumb is tricky.
        # Index: 8 (Tip), 6 (PIP)
        # Middle: 12 (Tip), 10 (PIP)
        # Ring: 16 (Tip), 14 (PIP)
        # Pinky: 20 (Tip), 18 (PIP)
        
        finger_tips = [8, 12, 16, 20]
        finger_pips = [6, 10, 14, 18]
        
        extended_count = 0
        wrist = (landmarks[0].x, landmarks[0].y)
        
        # For 4 fingers
        for tip_idx, pip_idx in zip(finger_tips, finger_pips):
            tip = (landmarks[tip_idx].x, landmarks[tip_idx].y)
            pip = (landmarks[pip_idx].x, landmarks[pip_idx].y)
            
            if calculate_distance(tip, wrist) > calculate_distance(pip, wrist):
                extended_count += 1
                
        # Thumb check (Tip vs IP)
        thumb_tip = (landmarks[4].x, landmarks[4].y)
        thumb_ip = (landmarks[3].x, landmarks[3].y)
        if calculate_distance(thumb_tip, wrist) > calculate_distance(thumb_ip, wrist):
            extended_count += 1
            
        return extended_count == 5
