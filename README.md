# HEART ATTACK — Cardiovascular Rhythm Thriller

![Python Version](https://shields.io)
![Library](https://shields.io)
![License](https://shields.io)

A hardcore, fast-paced 2D rhythm action game built entirely from scratch using **Python** and **Pygame**. Inspired by the adrenaline-pumping flow states of *Geometry Dash* and *Super Hexagon*, **Heart Attack** challenges both hemispheres of your brain with a unique two-hand coordination mechanic.

---

## 🇷🇺 Краткое описание (Russian)
**Heart Attack** — это хардкорный киберпанк ритм-экшен, написанный на чистом Python. Вы управляете неоновым сердцем в центре экрана. 
* **Правая рука (Мышь):** ЛКМ уничтожает левую линию аритмии, ПКМ — правую. Кликать нужно строго в бит музыки.
* **Левая рука (Клавиатура):** При серии идеальных попаданий начинается "Шторм" и экран утягивает в стороны. Нужно судорожно выравнивать баланс клавишами **A** и **D**, продолжая отстукивать ритм мышкой.

---

## 🎮 Gameplay Features

* **Two-Hand Coordination:** Your right hand keeps the cardiovascular rhythm (LMB for Left beat, RMB for Right beat), while your left hand fights screen destabilization using `A` and `D` keys during "Storm" events.
* **Inertia Physics:** The screen stabilization mechanic uses force velocity. Overcompensating by holding `A` too long will swing the screen violently to the left.
* **Procedural HD Graphics (Anti-Aliasing):** No blocky shapes. All vector objects (the heart and rhythm lines) generate smooth alpha-channel layers at runtime for a premium neon/bloom glow effect.
* **Resizable Virtual Canvas:** The entire game logic renders onto a fixed `1200x560` virtual surface, which scales flawlessly to fit any desktop window size or Fullscreen mode without losing pixel density or breaking hitboxes.
* **JSON Local Cache:** Automatically saves your high scores (0% to 100% progress system) and audio preferences into a local encrypted-style configuration cache.

## 🎵 Tracklist (NCS Powered)
1. **Easy Mode:** *Nekozilla [NCS Release]* — 4.5 Speed Factor.
2. **Medium Mode:** *Mountkid - Dino* — 7.5 Speed Factor + BG pulse fx.
3. **Hard Mode:** *Close (Brooks Remix)* — 13.0 Speed Factor + screen vibration fx.

---

## 🚀 How to Run (Development)

### Prerequisites
Make sure you have **Python 3.13+** installed. Install the required dependency:
```bash
pip install pygame
```

### Installation & Launch
1. Clone this repository:
   ```bash
   git clone https://github.com
   ```
2. Place your audio assets (`music1.mp3`, `music2.mp3`, `music3.mp3`, `perfect.wav`, `alarm.wav`) inside the root directory.
3. Run the engine:
   ```bash
   python main.py
   ```

---

## 📦 How to Build Standalone Bundle (.EXE)
To compile the game into a portable single executable for distribution:
```bash
pip install pyinstaller
pyinstaller --onefile --noconsole main.py
```
*Note: After compilation, copy your audio `.mp3` and `.wav` files into the newly generated `dist/` directory next to your `main.exe`.*

---

## 📜 License
This project is licensed under the MIT License - see the LICENSE file for details.

Developed by **Fortaki** (DTF Community).
