# ⏰ Digital Clock

**CodeLab | 100 Days of Code | Python Edition | Day 05**

A futuristic digital clock animation built with Python and Pygame, featuring glowing seven-segment digits, atmospheric smoke particles, and a reflective floor effect.

## ✨ Features

- Real-time digital clock displaying hours, minutes, and seconds.
- Custom seven-segment digit rendering.
- Blue glowing effects with multiple layers of blur.
- Reflective floor effect with fading illumination.
- Animated smoke particles with independent movement.
- Dark background with subtle unlit clock segments.
- Smooth animation running at 60 FPS.

## 🛠️ Technologies

- Python 3
- [Pygame](https://www.pygame.org/)
- `math`, `random`, and `time` (Python standard library)

## 💻 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/CodeLab-adm/digital-clock.git
```

### 2. Navigate to the project directory

```bash
cd digital-clock
```

### 3. Install the dependency

```bash
python3 -m pip install pygame
```

### 4. Run the application

```bash
python3 main.py
```

## 🎮 Controls

| Key | Action |
|---|---|
| `ESC` | Quit the application |

You can also close the window to exit.

## ⚙️ How It Works

The clock uses Python's `time` module to retrieve the current system time and Pygame to render and animate the scene.

- Seven-segment digits are constructed using custom polygon geometry.
- Multiple blur layers create the blue glow surrounding the digits.
- A flipped portion of the clock layer generates the floor reflection.
- Smoke sprites are animated using trigonometric functions.
- The glowing clock layer is rebuilt only when the displayed second changes, reducing unnecessary rendering work.

## 🎯 Project Goal

This project is part of **100 Days of Code: Python Edition**, an initiative by CodeLab to build practical projects, explore programming concepts, and share the learning journey.

**One day. One project. One step forward.**

---

**CodeLab**

*We don't just write code. We build things.*