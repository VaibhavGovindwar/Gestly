"""Find a working webcam: tries indexes 0-3 with each Windows backend.
Run: python scripts/camera_test.py  (then set camera_index in config/settings.json)"""
import sys
import cv2
backends=[("default",None)]
if sys.platform=="win32":
    backends=[("DirectShow",cv2.CAP_DSHOW),("MediaFoundation",cv2.CAP_MSMF),("default",None)]
found=False
for i in range(4):
    for name,backend in backends:
        cap=cv2.VideoCapture(i) if backend is None else cv2.VideoCapture(i,backend)
        ok=False
        if cap.isOpened():
            ok,frame=cap.read()
        print(f"index {i} backend {name}: opened={cap.isOpened()} frame={bool(ok)}")
        if ok and not found:
            print(f"  -> USE camera_index {i}"); found=True
        cap.release()
if not found:
    print("No camera gave a frame. Check: Windows Camera privacy settings, "
          "other apps using the camera, privacy shutter / Fn camera key, "
          "and Device Manager > Cameras.")
