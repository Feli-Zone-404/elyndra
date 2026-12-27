# ELYNDRA — Android preparation notes

This build adds on-screen touch zones for movement, jumping and attacking while retaining keyboard controls for desktop.

## Important build status

The project is still a Python/Pygame project. This ZIP is source code, not an installable APK. A real Android APK must be compiled with an Android packaging toolchain (typically Linux + Buildozer/python-for-android). The current environment has not compiled or device-tested an APK, so do not treat this as an installable app yet.

## Current touch controls

- Tap the lower-left zones to move left/right (hold for continuous movement).
- Tap JUMP for a jump; the second jump becomes available after unlocking SKY JUMP.
- Tap HIT to attack.
- Tap the screen on the title menu to start.
- Desktop keyboard controls remain available.

## Desktop run

```bash
python -m pip install -r requirements.txt
python main.py
```

## Next Android milestone

Before producing a release APK, test the game with an Android-compatible Pygame/SDL2 packaging setup, verify touch event behavior and save-file storage on-device, then sign the APK. This ZIP does not claim those steps have been completed.
