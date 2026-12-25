# Hand-tracking research (Phase 1)

Date: 2026-12-24. Environment available for this work: Linux x86-64 VM,
Python 3.12, **no webcam, no Windows, no macOS, no PowerPoint**. Anything
requiring those is marked unverified rather than claimed.

## Candidates

| Candidate | Architecture | Landmarks | Handedness | Licence (code / weights) | Packaging | Verdict |
|---|---|---|---|---|---|---|
| MediaPipe Hand Landmarker (Google) | BlazePalm detector (192x192) + landmark net (224x224 crop) | 21/hand, x/y/z + world | Yes | Apache-2.0 / Apache-2.0 | pip wheel (Win, macOS arm64, Linux); model ~7.8 MB `.task` file; Intel Mac wheel availability must be re-checked at release time | **Selected** |
| MMPose / RTMPose hand (OpenMMLab) | Top-down: needs a hand/person detector, then CSPNeXt + SimCC head | 21/hand | Not a first-class output of the hand model | Apache-2.0 / Apache-2.0 | Heavy: mmcv/mmpose/mmdet or ONNX export via rtmlib; detector adds latency + size | Strong runner-up; rejected for MVP on packaging/detector complexity, kept possible via the tracker interface |
| OpenPose (CMU) | Bottom-up body + hand refinement, C++ core | 21/hand (+body/face) | Via body model | **Non-commercial research only**; commercial licence via CMU | Heavy native build, GPU-oriented | Rejected: licence incompatible with a distributable product |
| YOLO pose (Ultralytics) | Single-stage detector + keypoint head | 17 **body** keypoints in official pose models — no official 21-point hand model; hand variants are third-party custom trainings of unclear provenance | No | AGPL-3.0 (or paid enterprise) for code and weights | Easy pip install, but AGPL obligations for distribution | Rejected: no official hand landmarks + AGPL |
| "Independent" ONNX hand models | Various | 21/hand | Varies | Varies | ONNX Runtime itself is only an inference engine | Investigated: the well-known ONNX hand-landmark models (OpenCV Zoo, PINTO0309 conversions, yakhyo/mediapipe-hand-landmark-onnx, anira) are **conversions of Google's MediaPipe weights**, Apache-2.0 because the original is. Changing runtime does not change provenance. A genuinely independent option is RTMPose exported to ONNX. |

Sources: MediaPipe Hand Landmarker docs/model card (ai.google.dev);
open-mmlab/mmpose repository and RTMPose project; CMU OpenPose LICENSE
(non-commercial); Ultralytics licence page (AGPL-3.0 / enterprise);
yakhyo/mediapipe-hand-landmark-onnx README (explicit MediaPipe provenance
of its ONNX weights); OpenCV Zoo model list.

## Decision
MediaPipe Hand Landmarker behind the `HandTracker` interface
(`gestly/core/hand_tracking.py`), because it is the only candidate
that simultaneously gives: a dedicated palm detector (no separate
detector to ship), 21 landmarks + handedness + confidence, Apache-2.0
code *and* weights, small model, CPU real-time design, and pip wheels for
Windows and Apple-Silicon macOS. RTMPose-ONNX is the documented fallback
if MediaPipe packaging fails on a target platform; the gesture engine
only consumes 21 landmarks, so swapping trackers does not touch it.

## Privacy / network behaviour
- Gestly's own code contains no networking imports
  (`scripts/check_no_network.py`, run in CI-able form; verified locally).
- The model is a local file; the app never downloads it at runtime.
- **Not yet verified:** network activity of the *packaged* app on Windows
  and macOS (needs those machines + a traffic monitor). No "zero network"
  claim is made for packaged builds until that test is done.

## Benchmarks actually measured here
Gesture-engine throughput on synthetic landmarks (Linux VM, Python 3.12):
20,000 frames, mean 0.024 ms/frame, p95 0.032 ms/frame
(`scripts/benchmark.py`). Tracker FPS/CPU/RAM/battery on real webcams and
on Windows/macOS: **not measured** (no such hardware here) — the benchmark
script is the repeatable harness to run there. No numbers are invented
for unmeasured platforms.
