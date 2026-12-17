# Sudoku Solver & Backtracking Visualizer

An interactive Sudoku game and algorithm visualizer built with **Python** and **Pygame**.

The project combines a playable Sudoku game with a visual backtracking solver, allowing users to either solve puzzles themselves or watch the algorithm work through a Sudoku step by step.

<p align="center">
  <img src=".github/screenshots/solver-demo.gif" width="400" alt="The backtracking solver filling in a Hard puzzle, placing numbers and backing out of dead ends until the board is solved">
</p>

## Play Online

**[Play Sudoku Solver](https://codebymariam.github.io/sudoku-solver/)**

No installation required.

## Screenshots

| Play Mode | Backtracking | Solved |
|:---:|:---:|:---:|
| <img src=".github/screenshots/play-mode.png" width="260" alt="Play Mode: a Medium puzzle in progress with a hint, pencil notes and the selected row, column and box highlighted"> | <img src=".github/screenshots/solver-backtracking.png" width="260" alt="Solver Mode: the algorithm hits a dead end and removes a number, shown in red"> | <img src=".github/screenshots/solver-solved.png" width="260" alt="Solver Mode: the finished board with the step and backtrack counts"> |
| Hints, pencil notes, timer and mistake tracking | A dead end turns red as the solver backs out | Solved in 161 steps with 53 backtracks |

## Features

### Play Mode

* Easy, Medium, and Hard puzzles
* Interactive Sudoku board
* Timer
* Mistake tracking
* 3 hints per puzzle
* Pencil notes
* Cell highlighting
* Keyboard and mouse controls
* New random puzzles

### Solver Mode

* Enter your own Sudoku puzzle
* Visualize the backtracking algorithm
* Watch numbers being placed and removed
* Step through the algorithm one move at a time
* Pause and resume solving
* Slow, Normal, and Fast visualization speeds
* Step and backtrack counters
* Invalid board detection
* Unsolvable puzzle detection

## How the Solver Works

The Sudoku solver uses a **backtracking algorithm**.

The algorithm:

1. Finds an empty cell.
2. Determines which numbers are valid for that position.
3. Tries a valid number.
4. Continues solving the remaining cells.
5. If it reaches a dead end, it removes the previous number and tries another option.
6. Repeats until the puzzle is solved or no solution exists.

The visualizer exposes these placement and backtracking steps so the solving process can be watched in real time.

## Technologies

* Python
* Pygame
* Backtracking algorithms
* Git & GitHub
* GitHub Pages
* Pygbag / WebAssembly

## Project Structure

```text
sudoku-solver/
│
├── assets/
│   ├── background.png
│   └── fonts/
│
├── sudoku/
│   ├── __init__.py
│   ├── board.py
│   ├── puzzles.py
│   └── solver.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Main Components

**`main.py`**
Handles the Pygame interface, user input, game modes, controls, animations, and solver visualization.

**`sudoku/board.py`**
Contains board validation and candidate-number logic.

**`sudoku/solver.py`**
Contains the backtracking Sudoku solver and generates the individual solving steps used by the visualizer.

**`sudoku/puzzles.py`**
Stores and provides Sudoku puzzles for the different difficulty levels.

## 💻 Run Locally

Clone the repository:

```bash
git clone https://github.com/codebymariam/sudoku-solver.git
cd sudoku-solver
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python3 main.py
```

## Controls

### Mouse

Click a cell and choose a number from the number pad.

### Keyboard

* `1–9` — enter a number
* `Backspace / Delete` — clear a cell
* `Arrow Keys` — move between cells
* `H` — use a hint in Play Mode
* `N` — toggle notes in Play Mode
* `S` — advance one solver step in Solver Mode
* `Space` — pause or resume the solver

## Web Version

The browser version is deployed through **GitHub Pages** and allows the Pygame application to run directly in the browser.

**Live Demo:**
https://codebymariam.github.io/sudoku-solver/

## What I Learned

This project helped me practice:

* Recursive backtracking
* Algorithm visualization
* Separating application logic into Python modules
* Event driven programming with Pygame
* State management for interactive applications
* Git and GitHub workflows
* Deploying a Python/Pygame application to the web

## Author

**Mariam**
GitHub: [@codebymariam](https://github.com/codebymariam)
