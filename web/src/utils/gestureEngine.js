import { calculateDistance } from "./geometry";

export class GestureEngine {
    static STATE_HOVER = "HOVER";
    static STATE_DRAW = "DRAW";
    static STATE_CLEAR = "CLEAR";

    constructor() {
        this.isDrawing = false;
    }

    determineState(landmarks) {
        if (!landmarks || landmarks.length === 0) {
            this.isDrawing = false;
            return GestureEngine.STATE_HOVER;
        }

        // Index 4: Thumb Tip
        // Index 8: Index Tip
        // Index 0: Wrist
        // Index 9: Middle MCP
        const thumbTip = landmarks[4];
        const indexTip = landmarks[8];
        const wrist = landmarks[0];
        const middleMcp = landmarks[9];

        // Calculate Hand Scale
        let handScale = calculateDistance(wrist, middleMcp);
        if (handScale < 0.01) handScale = 0.01;

        const pinchDist = calculateDistance(thumbTip, indexTip);

        // Dynamic Thresholds
        // Start: < 22% (Easy start)
        // Stop: > 50% (Hard stop - Sticky!)
        const startThreshold = handScale * 0.22;
        const endThreshold = handScale * 0.50;

        // Check for Clear (Open Palm)
        // Simple heuristic: if all fingers extended. 
        // Or check if pinchDist is very large? 
        // Let's rely on hand drawing logic for Open Palm: all 5 tips far from wrist.
        // Simplifying for React port:
        if (this._isHandOpen(landmarks)) {
            this.isDrawing = false;
            return GestureEngine.STATE_CLEAR;
        }

        // Hysteresis
        if (this.isDrawing) {
            if (pinchDist > endThreshold) {
                this.isDrawing = false;
                return GestureEngine.STATE_HOVER;
            } else {
                return GestureEngine.STATE_DRAW;
            }
        } else {
            if (pinchDist < startThreshold) {
                this.isDrawing = true;
                return GestureEngine.STATE_DRAW;
            } else {
                return GestureEngine.STATE_HOVER;
            }
        }
    }

    _isHandOpen() {
        // Check if tips are far from wrist compared to PIP joints?
        // Quick heuristic: If Pinky Tip (20) and Index Tip (8) are far apart?
        // Let's use the Python logic if possible or a simple spread check.
        // For now: Check distance of tips from wrist.
        // If all 5 tips are > Scale * 1.5 distance from wrist?
        // Let's use a simpler heuristic for Clear for now to specific "Open Palm"
        // Just reuse the Pinch distance logic primarily. CLEAR is explicitly 5 fingers.
        // We can iterate on this detection if needed.
        return false; // Placeholder for now, can implement robustly later.
    }
}
