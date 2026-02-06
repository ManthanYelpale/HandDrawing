import cv2
import numpy as np

class UIManager:
    """
    Manages the top toolbar and interactive buttons.
    """
    HEADER_HEIGHT = 85
    
    # Colors (BGR)
    COLOR_BLUE = (255, 0, 0)
    COLOR_GREEN = (0, 255, 0)
    COLOR_RED = (0, 0, 255)
    COLOR_YELLOW = (0, 255, 255)
    COLOR_ORANGE = (0, 165, 255)
    COLOR_PURPLE = (255, 0, 128)
    COLOR_PINK = (147, 20, 255)
    COLOR_BLACK = (0, 0, 0) # Real Black Ink
    COLOR_ERASER = (255, 255, 255) # White (Matches canvas)
    
    def __init__(self, width=1280):
        self.width = width
        self.buttons = []
        self._setup_layout()
        self.selected_tool = "BLUE" # Default

    def _setup_layout(self):
        # Define buttons: (x, y, w, h, color, text/id)
        # Layout: [CLR] [BLK] [RED] [ORG] [YEL] [GRN] [BLU] [PUR] [PNK] [ERA]
        btn_w = 80
        btn_h = 65
        gap = 10
        y = 10
        x = 20
        
        # 1. Clear Button
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': (50, 50, 50), 'action': 'CLEAR', 'text': 'CLR'})
        x += btn_w + gap
        
        # 2. Black
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_BLACK, 'action': 'SET_BLACK', 'text': ''})
        x += btn_w + gap

        # 3. Red
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_RED, 'action': 'SET_RED', 'text': ''})
        x += btn_w + gap
        
        # 4. Orange
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_ORANGE, 'action': 'SET_ORANGE', 'text': ''})
        x += btn_w + gap
        
        # 5. Yellow
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_YELLOW, 'action': 'SET_YELLOW', 'text': ''})
        x += btn_w + gap

        # 6. Green
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_GREEN, 'action': 'SET_GREEN', 'text': ''})
        x += btn_w + gap
        
        # 7. Blue
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_BLUE, 'action': 'SET_BLUE', 'text': ''})
        x += btn_w + gap
        
        # 8. Purple
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_PURPLE, 'action': 'SET_PURPLE', 'text': ''})
        x += btn_w + gap
        
        # 9. Pink
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': self.COLOR_PINK, 'action': 'SET_PINK', 'text': ''})
        x += btn_w + gap
        
        # 10. Eraser
        self.buttons.append({'rect': (x, y, btn_w, btn_h), 'color': (200, 200, 200), 'action': 'ERASER', 'text': 'ERA'})

    def draw_interface(self, frame):
        # Draw Header Background
        cv2.rectangle(frame, (0, 0), (self.width, self.HEADER_HEIGHT), (230, 230, 230), -1)
        
        for btn in self.buttons:
            x, y, w, h = btn['rect']
            color = btn['color']
            text = btn['text']
            action = btn['action']
            
            # Highlight selected tool
            is_selected = False
            if action == f"SET_{self.selected_tool}" or (action == "ERASER" and self.selected_tool == "ERASER"):
                is_selected = True
                
            # Draw Button Shadow
            cv2.rectangle(frame, (x+3, y+3), (x+w+3, y+h+3), (100, 100, 100), -1)
            
            # Draw Button Body
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, -1)
            
            # Draw Outline
            border_color = (0, 0, 0) if is_selected else (150, 150, 150)
            thickness = 3 if is_selected else 1
            cv2.rectangle(frame, (x, y), (x+w, y+h), border_color, thickness)
            
            # Draw Text
            if text:
                text_color = (255, 255, 255) if np.mean(color) < 128 else (0, 0, 0)
                font_scale = 0.8
                text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
                tx = x + (w - text_size[0]) // 2
                ty = y + (h + text_size[1]) // 2
                cv2.putText(frame, text, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, font_scale, text_color, 2)

    def check_interaction(self, cursor_pos):
        """
        Checks if the cursor clicked a button.
        Returns: Action String or None
        """
        if cursor_pos is None:
            return None
            
        cx, cy = cursor_pos
        
        # Only check if in header
        if cy > self.HEADER_HEIGHT:
            return None
            
        for btn in self.buttons:
            x, y, w, h = btn['rect']
            if x < cx < x + w and y < cy < y + h:
                return btn['action']
                
        return None

    def set_selected(self, action):
        if action.startswith("SET_"):
            self.selected_tool = action.replace("SET_", "")
        elif action == "ERASER":
            self.selected_tool = "ERASER"
            
    def get_active_color(self):
        if self.selected_tool == "BLUE": return self.COLOR_BLUE
        if self.selected_tool == "GREEN": return self.COLOR_GREEN
        if self.selected_tool == "RED": return self.COLOR_RED
        if self.selected_tool == "YELLOW": return self.COLOR_YELLOW
        if self.selected_tool == "ORANGE": return self.COLOR_ORANGE
        if self.selected_tool == "PURPLE": return self.COLOR_PURPLE
        if self.selected_tool == "PINK": return self.COLOR_PINK
        if self.selected_tool == "BLACK": return self.COLOR_BLACK
        if self.selected_tool == "ERASER": return self.COLOR_ERASER
        return self.COLOR_BLUE
