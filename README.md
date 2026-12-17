<h1 align="center">Sudoku Solver & Backtracking Visualizer</h1>

<p align="center">
  Play Sudoku yourself, or watch a backtracking algorithm solve it one move at a time.<br>
  Built with Python and Pygame, and playable in the browser.
</p>

<p align="center">
  <a href="https://codebymariam.github.io/sudoku-solver/"><img src="https://img.shields.io/badge/Play_in_your_browser-269dd5?style=for-the-badge" alt="Play in your browser"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Pygame-2.6.1-2f9e44" alt="Pygame 2.6.1">
  <img src="https://img.shields.io/badge/Web-WebAssembly-654ff0?logo=webassembly&logoColor=white" alt="Runs in the browser with WebAssembly">
</p>

<p align="center">
  <img src=".github/screenshots/solver-demo.gif" width="400" alt="The backtracking solver filling in a Hard puzzle, placing numbers and backing out of dead ends until the board is solved">
</p>

## Screenshots

| Play Mode | Backtracking | Solved |
|:---:|:---:|:---:|
| <img src=".github/screenshots/play-mode.png" width="260" alt="Play Mode: a Medium puzzle in progress with a hint, pencil notes and the selected row, column and box highlighted"> | <img src=".github/screenshots/solver-backtracking.png" width="260" alt="Solver Mode: the algorithm hits a dead end and removes a number, shown in red"> | <img src=".github/screenshots/solver-solved.png" width="260" alt="Solver Mode: the finished board with the step and backtrack counts"> |
| Hints, pencil notes, timer and mistake tracking | A dead end turns red as the solver backs out | Solved in 161 steps with 53 backtracks |

## Features

<table>
<tr>
<th width="50%">🎮 Play Mode</th>
<th width="50%">🧠 Solver Mode</th>
</tr>
<tr>
<td valign="top">

- Easy, Medium and Hard puzzles
- Timer and mistake tracking
- 3 hints per puzzle
- Pencil notes
- Highlighting for the selected row, column and box
- New random puzzle at any time
- Keyboard and mouse controls

</td>
<td valign="top">

- Enter any Sudoku puzzle
- Watch numbers being placed and removed
- Step through one move at a time
- Pause and resume
- Slow, Normal and Fast speeds
- Step and backtrack counters
- Detects invalid and unsolvable puzzles

</td>
</tr>
</table>

## How the solver works

The solver uses recursive **backtracking** with the **Minimum Remaining Values** (MRV) heuristic:

1. Pick the empty cell with the fewest valid numbers.
2. Place one of those numbers and move on to the next cell.
3. If a cell has no valid numbers left, that's a dead end. Undo the last choice (backtrack) and try the next option.
4. Repeat until the board is full, or until every option has failed and the puzzle has no solution.

The solver is a Python generator (`solve_visual`) that yields each placement and backtrack as a separate step. That's what lets the game animate the search, pause it, or advance it one step at a time.

## Controls

| Input | Action |
|---|---|
| Click a cell, then a number on the pad | Enter a number |
| `1`–`9` | Enter a number |
| `Backspace` / `Delete` | Clear a cell |
| Arrow keys | Move between cells |
| `H` | Use a hint (Play Mode) |
| `N` | Turn notes on or off (Play Mode) |
| `S` | Advance one solver step (Solver Mode) |
| `Space` | Pause or resume the solver |

## Run locally

```bash
git clone https://github.com/codebymariam/sudoku-solver.git
cd sudoku-solver
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Project structure

```text
sudoku-solver/
├── main.py            # Pygame interface: modes, input, drawing and solver animation
├── sudoku/
│   ├── board.py       # Board validation and candidate numbers
│   ├── solver.py      # Backtracking solver that yields each step
│   └── puzzles.py     # Puzzle bank for Easy, Medium and Hard
├── assets/            # Background image and pixel fonts
└── requirements.txt
```

## Built with

- **Python** and **Pygame** for the game
- **Pygbag**, which packages the game as WebAssembly so it runs in the browser
- **GitHub Actions** and **GitHub Pages**, which rebuild and publish the web version on every push to `main`

## What I learned

- Recursive backtracking and the MRV heuristic
- Visualizing an algorithm step by step with a generator
- Splitting application logic into Python modules
- Event-driven programming and state management in Pygame
- Git and GitHub workflows
- Deploying a Python game to the web

## Author

**Mariam** · [@codebymariam](https://github.com/codebymariam)
