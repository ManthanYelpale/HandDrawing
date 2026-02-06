import cv2
import numpy as np
import math
import time

class OneEuroFilter:
    def __init__(self, t0, x0, dx0=0.0, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
        self.t_prev = t0
        self.x_prev = x0
        self.dx_prev = dx0
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff

    def smoothing_factor(self, t_e, cutoff):
        r = 2 * math.pi * cutoff * t_e
        return r / (r + 1)

    def exponential_smoothing(self, a, x, x_prev):
        return a * x + (1 - a) * x_prev

    def filter(self, t, x):
        t_e = t - self.t_prev

        # The filtered derivative of the signal.
        a_d = self.smoothing_factor(t_e, self.d_cutoff)
        dx = (x - self.x_prev) / t_e
        dx_hat = self.exponential_smoothing(a_d, dx, self.dx_prev)

        # The filtered signal.
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        a = self.smoothing_factor(t_e, cutoff)
        x_hat = self.exponential_smoothing(a, x, self.x_prev)

        self.x_prev = x_hat
        self.dx_prev = dx_hat
        self.t_prev = t
        return x_hat

class DrawingEngine:
    """
    Manages the canvas and drawing strokes.
    """
    def __init__(self, width=1280, height=720, smoothing_factor=None): # factor ignored now
        # White Canvas (255) instead of Black (0)
        self.canvas = np.ones((height, width, 3), dtype=np.uint8) * 255
        self.prev_point = None
        self.current_pos = None
        self.brush_color = (0, 0, 0) # Default Black
        
        # One Euro Filters for X and Y
        # Tuned for Centroid: beta = 0.001 gives a tiny boost when moving fast,
        # helpng the cursor "catch up" to the pinch midpoint without shaking.
        self.oef_x = OneEuroFilter(time.time(), 0, min_cutoff=0.4, beta=0.001, d_cutoff=1.0)
        self.oef_y = OneEuroFilter(time.time(), 0, min_cutoff=0.4, beta=0.001, d_cutoff=1.0)

    def update_position(self, raw_point, state):
        """
        Updates the cursor position with smoothing.
        raw_point: tuple (x, y)
        state: current gesture state
        """
        if raw_point is None:
            return None

        rx, ry = raw_point
        t = time.time()
        
        # Apply One Euro Filter
        nx = int(self.oef_x.filter(t, rx))
        ny = int(self.oef_y.filter(t, ry))
        self.current_pos = (nx, ny)

        if state == "DRAW":
            if self.prev_point is not None:
                # Eraser should be thicker
                # Check for white (Eraser) color
                is_eraser = (self.brush_color == (255, 255, 255))
                thickness = 35 if is_eraser else 15
                cv2.line(self.canvas, self.prev_point, self.current_pos, self.brush_color, thickness)
            self.prev_point = self.current_pos
        elif state == "HOVER":
            self.prev_point = None
        elif state == "CLEAR":
            self.clear_canvas()
            self.prev_point = None

        return self.current_pos

    def set_color(self, color):
        """
        Sets the current drawing color. (B, G, R)
        """
        self.brush_color = color

    def clear_canvas(self):
        self.canvas[:] = 255

    def get_canvas(self):
        return self.canvas
