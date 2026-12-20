# Mobile test

Simulator or emulator only, unless the user asks for their own device. Build with the repo's or kit's command, and test the current build. Scratch files (screenshots, dumps) go outside the repo.

## iOS
Use the session's iOS Simulator tools: attach first, then build and launch; read the screen as text, screenshot only for layout. Tools missing (not macOS, no Xcode) → untested.

## Android
`adb` from the shell (`adb devices`; several → pass `-s <serial>` every time; none → ask the user to start an emulator or name the AVD).
- Install and start: `adb install -r <apk>`, `adb shell am start -n <package>/<activity>`.
- Read the screen: `adb exec-out uiautomator dump /dev/tty`; tap the center of the element's `bounds` (`[left,top][right,bottom]`).
- Act: `adb shell input tap <x> <y>`, `input text` (`%s` for a space), `input swipe`, `input keyevent`.
- Screenshot: `adb exec-out screencap -p > <scratch>/screen.png`. Crash or error: `adb logcat -d -t 200`.
- No uninstall, `pm clear` or wipe without asking.

## Both
Add where they apply: rotation, keyboard covering fields, back navigation, no network (only if it can be switched back), denied permission.
