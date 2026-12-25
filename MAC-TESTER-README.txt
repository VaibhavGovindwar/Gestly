Gestly — Mac tester pack (1.0.0)
================================
Thanks for testing! Gestly controls PowerPoint with hand gestures:
two fingers = next slide, one finger = previous, open palm = pause,
fist hold = exit slideshow. Camera is processed locally only.

You need: a Mac, Microsoft PowerPoint, a webcam, Python 3.11/3.12,
and the file hand_landmarker.task (sent separately).

1. Unzip Gestly-1.0.0.zip and open the Gestly folder in Terminal.
2. Run:  bash setup-mac.sh
3. Copy hand_landmarker.task into the models/ folder.
4. Run:  ./.venv/bin/python scripts/doctor.py
5. Run:  ./.venv/bin/python -m gestly.app.main
6. Allow Camera permission. Start a PowerPoint slideshow and allow
   Automation permission for PowerPoint when macOS asks
   (System Settings > Privacy & Security > Automation).
7. Check the transparent notch at top-centre: "Gestly is active".
8. Try: two fingers (next), one finger (previous), palm (pause),
   fist hold (exit). Both hands should work.

Please report pass/fail for each, your Mac model + macOS version,
and paste any error text / screenshot if something fails:
[ ] App launches          [ ] Camera + hand detected
[ ] Notch appears         [ ] Next / previous work
[ ] Pause / exit work     [ ] Camera off after slideshow
