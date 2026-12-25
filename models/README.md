# Hand model
Gestly uses Google's MediaPipe Hand Landmarker model
(`hand_landmarker.task`, Apache-2.0). The model file is **not** committed
to git; installers bundle it. For development, download it from Google's
MediaPipe model storage (see https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)
and place it at `models/hand_landmarker.task`, recording its SHA-256 in
release notes. The app itself never downloads anything at runtime.
