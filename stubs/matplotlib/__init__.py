"""Minimal matplotlib stub for packaging.

MediaPipe imports matplotlib at load time, but Gestly never plots.
Bundling real matplotlib crashes PyInstaller on Python 3.10, so the
Windows/macOS builds ship this stub instead. Source runs use the
real matplotlib from the venv (stubs/ is only on the build path).
"""
__version__ = "0.0.0-stub"
def __getattr__(name):
    return _Dummy()
class _Dummy:
    def __call__(self, *a, **k): return _Dummy()
    def __getattr__(self, name): return _Dummy()
