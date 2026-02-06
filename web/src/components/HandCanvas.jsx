import React, { useEffect, useRef, useState, useCallback } from 'react';
import Webcam from 'react-webcam';
import { FilesetResolver, HandLandmarker } from '@mediapipe/tasks-vision';
import { OneEuroFilter } from '../utils/oneEuroFilter';
import { GestureEngine } from '../utils/gestureEngine';
import { calculateDistance } from '../utils/geometry';


const VIDEO_WIDTH = 1280;
const VIDEO_HEIGHT = 720;

export function HandCanvas({ color, onClearRef }) {
    const webcamRef = useRef(null);
    const canvasRef = useRef(null); // Drawing Canvas
    const cursorRef = useRef(null); // Cursor Overlay
    const landmarkerRef = useRef(null);

    // Logic State
    const gestureEngine = useRef(new GestureEngine());
    // Use useState for lazy initialization to avoid impure constructor calls during render
    const [filterX] = useState(() => new OneEuroFilter(Date.now() / 1000, 0, 0, 1.0, 0.0));
    const [filterY] = useState(() => new OneEuroFilter(Date.now() / 1000, 0, 0, 1.0, 0.0));
    const prevPoint = useRef(null);

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    // Initialize MediaPipe
    // Initialize MediaPipe
    useEffect(() => {
        const initLandmarker = async () => {
            try {
                console.log("Loading Vision Tasks...");
                // Use a recent 0.10.x version for the WASM binary
                const vision = await FilesetResolver.forVisionTasks(
                    "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.20/wasm"
                );

                console.log("Creating HandLandmarker...");
                landmarkerRef.current = await HandLandmarker.createFromOptions(vision, {
                    baseOptions: {
                        modelAssetPath: "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
                        delegate: "GPU"
                    },
                    runningMode: "VIDEO",
                    numHands: 1
                });
                console.log("HandLandmarker created successfully!");
                setLoading(false);
            } catch (error) {
                console.error("FAILED to initialize MediaPipe:", error);
                setError(error.message || "Failed to load MediaPipe. Check connection.");
                setLoading(false);
            }
        };

        initLandmarker();
    }, []);

    const clearCanvas = useCallback(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        ctx.clearRect(0, 0, canvas.width, canvas.height);
    }, []);

    // Expose clear function to parent
    useEffect(() => {
        if (onClearRef) onClearRef.current = clearCanvas;
    }, [clearCanvas, onClearRef]);

    // Main Loop
    useEffect(() => {
        let animationFrameId;
        let lastVideoTime = -1;

        const renderLoop = () => {
            if (
                webcamRef.current &&
                webcamRef.current.video &&
                webcamRef.current.video.readyState === 4 &&
                landmarkerRef.current
            ) {
                const video = webcamRef.current.video;
                const now = Date.now();

                if (video.currentTime !== lastVideoTime) {
                    lastVideoTime = video.currentTime;

                    const results = landmarkerRef.current.detectForVideo(video, now);

                    if (results.landmarks && results.landmarks.length > 0) {
                        const landmarks = results.landmarks[0];

                        // Debug Log (Throttled)
                        if (Date.now() % 1000 < 50) {
                            console.log("Landmarks detected. Hand Scale:", calculateDistance(landmarks[0], landmarks[9]));
                        }

                        const state = gestureEngine.current.determineState(landmarks);

                        // Debug State
                        if (Date.now() % 500 < 20) {
                            console.log("Current State:", state);
                        }

                        const thumb = landmarks[4];
                        const index = landmarks[8];
                        const rawX = (thumb.x + index.x) / 2;
                        const rawY = (thumb.y + index.y) / 2;
                        const flippedX = 1.0 - rawX;

                        // Use flippedX to match mirrored video
                        const smoothX = filterX.filter(now / 1000, flippedX * VIDEO_WIDTH);
                        const smoothY = filterY.filter(now / 1000, rawY * VIDEO_HEIGHT);

                        // Visual Debug
                        const cursorCanvas = cursorRef.current;
                        const cCtx = cursorCanvas.getContext('2d');
                        cCtx.clearRect(0, 0, cursorCanvas.width, cursorCanvas.height);

                        // Draw Cursor (Kids UI: Hollow = Up, Solid = Down)
                        cCtx.beginPath();
                        const radius = state === GestureEngine.STATE_DRAW ? 20 : 10;
                        cCtx.arc(smoothX, smoothY, radius, 0, 2 * Math.PI);

                        if (state === GestureEngine.STATE_DRAW) {
                            cCtx.fillStyle = color;
                            cCtx.fill();
                            cCtx.lineWidth = 4;
                            cCtx.strokeStyle = 'white';
                            cCtx.stroke();
                        } else {
                            // HOVER STATE (Hollow Ring)
                            cCtx.strokeStyle = color;
                            cCtx.lineWidth = 3;
                            cCtx.stroke();
                            // Inner dot for precision
                            cCtx.beginPath();
                            cCtx.arc(smoothX, smoothY, 2, 0, 2 * Math.PI);
                            cCtx.fillStyle = color;
                            cCtx.fill();
                        }

                        // DEBUG TEXT ON SCREEN
                        cCtx.font = "30px Arial";
                        cCtx.fillStyle = "red";
                        cCtx.fillText(`State: ${state}`, 50, 100);
                        cCtx.fillText(`X: ${Math.round(smoothX)} Y: ${Math.round(smoothY)}`, 50, 140);
                        cCtx.fillText(`HandScale: ${calculateDistance(landmarks[0], landmarks[9]).toFixed(3)}`, 50, 180);

                        // Drawing Logic
                        const canvas = canvasRef.current;
                        const ctx = canvas.getContext('2d');

                        if (state === GestureEngine.STATE_DRAW) {
                            if (prevPoint.current) {
                                ctx.beginPath();
                                ctx.moveTo(prevPoint.current.x, prevPoint.current.y);
                                ctx.lineTo(smoothX, smoothY);
                                ctx.strokeStyle = color;
                                ctx.lineWidth = color === '#FFFFFF' ? 35 : 15;
                                ctx.lineCap = 'round';
                                ctx.stroke();
                            }
                            prevPoint.current = { x: smoothX, y: smoothY };
                        } else {
                            prevPoint.current = null;
                        }

                        if (state === GestureEngine.STATE_CLEAR) clearCanvas();
                    } else {
                        // No Hand Detected
                        const cursorCanvas = cursorRef.current;
                        const cCtx = cursorCanvas.getContext('2d');
                        cCtx.clearRect(0, 0, cursorCanvas.width, cursorCanvas.height);
                        cCtx.font = "30px Arial";
                        cCtx.fillStyle = "gray";
                        cCtx.fillText("NO HAND DETECTED", 50, 100);
                    }
                }
            }
            animationFrameId = requestAnimationFrame(renderLoop);
        };

        renderLoop();
        return () => cancelAnimationFrame(animationFrameId);
    }, [color, clearCanvas, filterX, filterY]);

    return (
        <div className="relative w-screen h-screen overflow-hidden bg-white">
            {/* Hidden Webcam */}
            <Webcam
                ref={webcamRef}
                className="absolute inset-0 w-full h-full object-cover -z-10 mirrored"
                width={VIDEO_WIDTH}
                height={VIDEO_HEIGHT}
                screenshotFormat="image/jpeg"
                onUserMedia={() => console.log("Webcam connected")}
                onUserMediaError={(err) => setError("Webcam failed: " + err.message)}
            />

            {/* Error State */}
            {error && (
                <div className="absolute inset-0 flex items-center justify-center z-50 bg-red-100/90 text-red-600 p-8 text-center">
                    <div>
                        <h2 className="text-3xl font-bold mb-4">Initialisation Error</h2>
                        <p className="text-xl font-mono">{error}</p>
                        <button
                            onClick={() => window.location.reload()}
                            className="mt-6 px-6 py-3 bg-red-600 text-white rounded-full font-bold hover:bg-red-700 transition"
                        >
                            Retry
                        </button>
                    </div>
                </div>
            )}

            {/* Loading State */}
            {loading && (
                <div className="absolute inset-0 flex items-center justify-center z-50 bg-white">
                    <div className="text-2xl font-bold text-gray-500 animate-pulse">
                        Loading Vision Models...
                    </div>
                </div>
            )}

            {/* Drawing Canvas */}
            <canvas
                ref={canvasRef}
                width={VIDEO_WIDTH}
                height={VIDEO_HEIGHT}
                className="absolute inset-0 w-full h-full object-cover"
            />

            {/* Cursor Overlay */}
            <canvas
                ref={cursorRef}
                width={VIDEO_WIDTH}
                height={VIDEO_HEIGHT}
                className="absolute inset-0 w-full h-full object-cover pointer-events-none"
            />
        </div>
    );
}
