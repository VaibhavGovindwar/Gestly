# macOS packaging (not yet built/tested on a Mac)
1. On macOS: `pyinstaller --windowed --onedir --name Gestly app/main.py`
   (or `pyside6-deploy`, which uses Nuitka).
2. Add `NSCameraUsageDescription` and an Apple Events usage description to
   the app bundle's Info.plist.
3. Sign with a Developer ID certificate, notarize with `notarytool`, staple.
4. Wrap the .app in a .dmg (`hdiutil create`).
Apple Silicon and Intel need separate builds (PyInstaller does not
cross-compile); MediaPipe wheel availability must be checked per-arch.
