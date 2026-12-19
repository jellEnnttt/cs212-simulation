# CS 212 Final Project - Cellular Automata Simulator

Topic: Cellular Automata (Conway's Game of Life and variants)
Language: Python 3.9+ (tested 3.13), GUI: Tkinter (built in, no pip installs)
Supported OS: Windows 10/11, macOS, Linux

## How to run in VS Code
1. Install Python from https://www.python.org/downloads/ (Windows: tick "Add python.exe to PATH").
2. Install the **Python** extension in VS Code (Extensions icon > search "Python" > Install).
3. Extract the ZIP. In VS Code: **File > Open Folder...** and choose the `CS212_Simulation` folder.
4. Open `main.py`, then press the **Run** triangle (top right), or open **Terminal > New Terminal** and type:

       python main.py

   (macOS/Linux: `python3 main.py`. Linux may also need `sudo apt install python3-tk`.)

To run the model tests (no window opens):

       python test_engine.py

## Files
| File | Purpose |
|---|---|
| `main.py` | Tkinter window, controls, drawing, manual viewer |
| `life_engine.py` | Simulation logic and input validation (no GUI code) |
| `test_engine.py` | 19 automated tests |
| `assets/sorsu_logo.png`, `assets/cict_logo.png` | Official logos (square, shown at equal proportions) |
| `docs/USER_MANUAL.txt` | Manual shown by the app's Help button |
| `docs/DESIGN_AND_TESTING_SUMMARY.md` | Design and testing summary for submission |

Keep `assets/` and `docs/` next to `main.py`.

## Make a double-click app (.exe) - no Python needed for users
**Option A (on your own Windows PC):** double-click `build_exe.bat`. The app appears in `dist\CellularAutomataSimulator.exe`.

**Option B (GitHub builds it for you):** push this folder to a GitHub repo (branch `main`). Open the **Actions** tab, wait for "Build Windows app" to finish, open the run, and download the `CellularAutomataSimulator-windows` artifact.
