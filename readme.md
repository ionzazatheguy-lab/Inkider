# E-ink Emulator

A desktop emulator for a 296x128 e-ink display.It compiles your Arduino-style `.ino` sketch as C++ , runs it , and draws whatever the sketch "sends to the display" in a pygame window, so you can develop e-ink UIs without flashing hardware every time and prototype without an actual e-ink display

![E-ink emulator screenshot](screenshot.png)

## Why

E ink displays are costly as compared to tfts and oleds and therefore it is better to make sure it looks as good as one imagines in his head

## Requirements

- Python 3.10+
- `pygame-ce` (`pip install pygame-ce`). Don't install it alongside regular `pygame`.
- `g++` with C++17 support 

## Usage

```bash
python emulator.py                      # runs sketch/sketch.ino
python emulator.py path/to/other.ino    # runs a different sketch
```
On launch the emulator compiles the sketch to `sketch_emu` (`sketch_emu.exe` on Windows), starts it and opens a window. Close the window to quit.

## How it works

```
sketch.ino --g++ --> sketch_emu --stdout text commands --> emulator.py --> pygame window
```

The sketch doesn't talk to real hardware. Instead it prints one drawing command per line to stdout, and the emulator reads and draws them. The emulator keeps two buffers, like a real e-ink panel:

- **hardware screen**: where commands draw immediately ( panel memory)
- **shown screen**: only updated when the sketch sends `SHOW` (the panel's actual image)

## Command reference

Colors: `0` = ink or black, `1` = paper or white . Lines that aren't valid commands are ignored.
Example:

Example of what sketch prints to stdout :
```
FILL 1
RECT 10 20 60 40 0
CHAR 12 24 2 0 65
SHOW 0
```

## AI DECLARATION
AI was used for the C++ side of the project that is the sketch emulation code(`sketch_emu`) that lets arduino ide sketches compile with g++ and prints drawing commands also with the `build()` function that compiles it and the sample e ink display sketch code. Rest everything was done by me as i have always been interested in pygame and wanted to use it for improving my hardware projects. So mostly my time was spent deciding on the system and the learning using pygame.

