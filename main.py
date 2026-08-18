Pasted text(20260818-194300).txt
Document
Pasted text(20260818-194509).txt
Document
Pasted text(20260818-194706).txt
Document
my git ignore # Python
__pycache__/
*.py[cod]
*$py.class

# Virtual environments
venv/
.venv/
env/

# macOS
.DS_Store

# VS Code
.vscode/

# PyCharm
.idea/

# Test/cache files
.pytest_cache/
.coverage

# Build files
build/
dist/
*.egg-info/ my read is empty my main: my req pygame
Pasted text(20260818-200400).txt
Document

That’s completely normal. sudoku/__init__.py can be empty.

Its main purpose is to tell Python that the sudoku folder is a package, so imports like:

from sudoku.board import board_is_valid
from sudoku.solver import solve_visual

work cleanly.

You do not need to put anything inside it right now.

So this is fine:

sudoku/
├── __init__.py   ← empty
├── board.py
├── puzzles.py
└── solver.py

If later you wanted, you could expose selected functions from __init__.py, but for your project there’s no need. Empty is perfectly acceptable.

Pasted text(20260818-203218).txt
Document
less ai comment more me comments : unnessary line remove idk 

Yeah — the code itself is fine, but the comments are way too structured, which is what makes it feel AI-ish. The repeated:

# =========================================================
# SOMETHING
# =========================================================

and comments before almost every tiny action are unnecessary.

I’d make it look more like code you actually wrote while building it: fewer comments, shorter comments, only where they help.

For example, at the top, instead of:

# =========================================================
# INITIALIZE PYGAME
# =========================================================


pygame.init()




# =========================================================
# WINDOW
# =========================================================

just do:

pygame.init()


# window setup
WIDTH = 660
HEIGHT = 900

Your current file has those large section dividers everywhere.

Same with:

# =========================================================
# PLAY MODE HELPERS
# =========================================================

I'd just make it:

# play mode

And this:

# =========================================================
# SOLVER SPEED
# =========================================================

can just become:

# solver speed
Comments I would completely delete

Stuff like this is obvious from the code:

# Selected Play Mode difficulty.
difficulty = "Medium"

Just:

difficulty = "Medium"

I'd also remove comments like:

# Solver Mode requires at least one clue.

because the next line literally says:

if mode == "SOLVER":
    if count_numbers(board) == 0:

Same with:

# Reject invalid boards before solving.
# Preserve the entered clues.

Those are readable from the code itself.

Your main loop is the biggest offender 😭

You currently have comments like:

# -----------------------------------------------------
# EVENTS
# -----------------------------------------------------

then:

# =================================================
# MOUSE INPUT
# =================================================

then:

# ---------------------------------------------
# MODE BUTTONS
# ---------------------------------------------

then difficulty, board click, number buttons, solve, hint, notes, clear cell, etc.

I'd reduce all of that to maybe:

while running:
    for event in pygame.event.get():


        if event.type == pygame.QUIT:
            running = False


        # mouse controls
        if event.type == pygame.MOUSEBUTTONDOWN:

Then no comments for every individual button.

Later:

        # keyboard controls
        if event.type == pygame.KEYDOWN:

That's enough.

Keep comments where the logic is actually weird

This is the kind of comment I would keep, but shorten:

Current:

# A full valid board means the final move solved the puzzle.
# This lets STEP finish on the last actual move instead of
# requiring one extra click just to detect StopIteration.

I'd write:

# finish on the last move instead of needing an extra STEP

That sounds much more natural and actually explains something non-obvious.

Same here:

# Exhaust the visual solver generator. It mutates
# solved_board until the completed solution remains.

Could become:

# run the solver through to get the finished board
for _ in generator:
    pass
One actual unnecessary line

I found this:

notes_label = "NOTES ON" if notes_mode else "NOTES OFF"

but notes_label isn't used afterward in draw_status(). The displayed stats use difficulty, time, mistakes, and hints instead.

So delete:

notes_label = "NOTES ON" if notes_mode else "NOTES OFF"

That's genuinely unnecessary.

Don't remove these

Keep:

import asyncio

and:

await asyncio.sleep(0)

because those are now needed for your browser version.

Also keep:

if __name__ == "__main__":
    asyncio.run(main())
The style I'd use throughout

More like:

# window setup


# colors


# fonts


# game state


# play mode


# solver settings


# drawing


# controls


# solver


# main loop

And that's basically it. Maybe 10–15 comments total instead of hundreds.

Your functions already have good names like use_hint(), clear_selected(), start_solver(), draw_board(), etc., so the code usually explains itself.

If you want, I can take this exact main.py you uploaded and give you a cleaned version with the unnecessary comments/lines removed without changing how the game works.

give me the entire fie 

Done — I cleaned the entire main.py for you.

I kept the game logic the same, but removed the huge template-looking comment dividers, most obvious comments/docstrings, and the unused notes_label line from draw_status(). Your original had a lot of repeated section headers and comments around self-explanatory code.

The remaining comments are short and more natural, like:

# game state
# solver speed
# get the finished board
# keep the clues the user entered

I also checked the cleaned file and it passes Python syntax compilation.

Replace your current main.py with this one:

Download cleaned main.py

I did not remove asyncio, await asyncio.sleep(0), or the browser-related code, so your GitHub Pages version should still work. 

main.py
Code

Library
/
main.py
import asyncio
import pygame

from copy import deepcopy
from pathlib import Path

from sudoku.board import (
    board_is_valid,
    get_candidates,
)

from sudoku.solver import solve_visual

from sudoku.puzzles import (
    get_play_puzzle,
    get_blank_board,
)

# setup

pygame.init()


WIDTH = 660
HEIGHT = 900

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sudoku Solver & Backtracking Visualizer")

clock = pygame.time.Clock()

# assets

ASSETS = Path(__file__).parent / "assets"
FONT_DIR = ASSETS / "fonts"

background_image = pygame.image.load(
    str(ASSETS / "background.png")
).convert()

background_image = pygame.transform.smoothscale(
    background_image,
    (WIDTH, HEIGHT),
)

# colors

CELL_COLOR = (240, 248, 252)
RELATED_COLOR = (215, 237, 247)
SELECTED_COLOR = (158, 215, 241)

GRID_COLOR = (75, 137, 177)
THICK_GRID = (36, 89, 132)

GIVEN_NUMBER = (29, 63, 92)
USER_NUMBER = (19, 139, 181)
HINT_NUMBER = (111, 96, 170)

WHITE = (255, 255, 255)

BUTTON_BLUE = (38, 157, 213)
BUTTON_AQUA = (67, 199, 213)
BUTTON_DARK = (45, 111, 164)
BUTTON_DISABLED = (150, 185, 200)

SUCCESS_COLOR = (159, 228, 197)
BACKTRACK_COLOR = (247, 151, 166)
ERROR_COLOR = (213, 72, 86)

TEXT_COLOR = (40, 89, 129)

# fonts

def load_font(path, size, fallback_name="Arial", bold=False):

    try:
        return pygame.font.Font(str(path), size)
    except (FileNotFoundError, OSError):
        return pygame.font.SysFont(
            fallback_name,
            size,
            bold=bold,
        )


title_font = load_font(
    FONT_DIR / "PressStart2P-Regular.ttf",
    24,
    bold=True,
)

subtitle_font = load_font(
    FONT_DIR / "PixelifySans-Regular.ttf",
    18,
)

number_font = load_font(
    FONT_DIR / "PixelifySans-Regular.ttf",
    30,
    bold=True,
)

button_font = load_font(
    FONT_DIR / "Silkscreen-Regular.ttf",
    17,
    bold=True,
)

small_button_font = load_font(
    FONT_DIR / "Silkscreen-Regular.ttf",
    14,
    bold=True,
)

status_font = load_font(
    FONT_DIR / "PixelifySans-Regular.ttf",
    18,
)

stats_font = load_font(
    FONT_DIR / "Silkscreen-Regular.ttf",
    14,
    bold=True,
)

candidate_font = load_font(
    FONT_DIR / "PixelifySans-Regular.ttf",
    13,
)

# board layout

GRID_SIZE = 450
CELL_SIZE = GRID_SIZE // 9

GRID_X = (WIDTH - GRID_SIZE) // 2
GRID_Y = 160

# game state

mode = "PLAY"

difficulty = "Medium"

# play mode

def build_solution(puzzle):

    solved_board = deepcopy(puzzle)
    generator = solve_visual(solved_board)

    # get the finished board
    for _ in generator:
        pass

    return solved_board


original_board, board = get_play_puzzle(difficulty)
solution_board = build_solution(original_board)


selected_cell = None

message = (
    "Play Mode: solve the puzzle yourself "
    "or visualize the solution."
)

solving = False
paused = False

solver_generator = None

active_cell = None
active_number = None
active_action = None

step_count = 0
backtrack_count = 0

mistakes = 0
game_start_time = pygame.time.get_ticks()
game_end_time = None
wrong_cell = None
wrong_cell_until = 0

hints_remaining = 3
notes_mode = False
player_notes = [[set() for _ in range(9)] for _ in range(9)]
hint_cells = set()


def reset_play_tracking():

    global solution_board
    global mistakes
    global game_start_time
    global game_end_time
    global wrong_cell
    global wrong_cell_until
    global hints_remaining
    global notes_mode
    global player_notes
    global hint_cells

    solution_board = build_solution(original_board)
    mistakes = 0
    game_start_time = pygame.time.get_ticks()
    game_end_time = None
    wrong_cell = None
    wrong_cell_until = 0
    hints_remaining = 3
    notes_mode = False
    player_notes = [[set() for _ in range(9)] for _ in range(9)]
    hint_cells = set()


def get_elapsed_seconds():

    end_time = game_end_time

    if end_time is None:
        end_time = pygame.time.get_ticks()

    return max(0, (end_time - game_start_time) // 1000)


def format_time(total_seconds):

    minutes = total_seconds // 60
    seconds = total_seconds % 60

    return f"{minutes:02d}:{seconds:02d}"


def remove_peer_notes(row, col, number):

    if mode != "PLAY":
        return

    for index in range(9):
        player_notes[row][index].discard(number)
        player_notes[index][col].discard(number)

    start_row = (row // 3) * 3
    start_col = (col // 3) * 3

    for r in range(start_row, start_row + 3):
        for c in range(start_col, start_col + 3):
            player_notes[r][c].discard(number)


def toggle_notes_mode():

    global notes_mode
    global message

    if mode != "PLAY" or solving:
        return

    if game_end_time is not None:
        return

    notes_mode = not notes_mode
    state = "ON" if notes_mode else "OFF"
    message = f"Notes {state}: number keys now {'toggle pencil marks' if notes_mode else 'enter answers'}."


def use_hint():

    global hints_remaining
    global message
    global game_end_time
    global wrong_cell

    if mode != "PLAY" or solving:
        return

    if game_end_time is not None:
        return

    if hints_remaining <= 0:
        message = "No hints remaining."
        return

    if selected_cell is None:
        message = "Select an empty cell first, then press HINT."
        return

    row, col = selected_cell

    if original_board[row][col] != 0:
        message = "That cell is already one of the puzzle clues."
        return

    if (row, col) in hint_cells:
        message = "That cell was already revealed by a hint."
        return

    if board[row][col] != 0:
        message = "Select an empty cell to use a hint."
        return

    number = solution_board[row][col]
    board[row][col] = number
    player_notes[row][col].clear()
    hint_cells.add((row, col))
    remove_peer_notes(row, col, number)
    hints_remaining -= 1
    wrong_cell = None

    if board == solution_board:
        game_end_time = pygame.time.get_ticks()
        elapsed = format_time(get_elapsed_seconds())
        message = f"Puzzle complete! {elapsed} | {mistakes} mistake(s)"
    else:
        message = (
            f"Hint: row {row + 1}, column {col + 1} is {number}. "
            f"{hints_remaining} hint(s) left."
        )

# solver speed

speed_mode = "Normal"

SPEED_SETTINGS = {
    "Slow": {
        "delay": 180,
        "steps": 1,
    },
    "Normal": {
        "delay": 40,
        "steps": 1,
    },
    "Fast": {
        "delay": 0,
        "steps": 50,
    },
}

last_solver_update = 0

# buttons

play_mode_button = pygame.Rect(
    190,
    78,
    130,
    38,
)

solver_mode_button = pygame.Rect(
    340,
    78,
    130,
    38,
)

easy_button = pygame.Rect(196, 120, 84, 30)
medium_button = pygame.Rect(288, 120, 84, 30)
hard_button = pygame.Rect(380, 120, 84, 30)

difficulty_buttons = {
    "Easy": easy_button,
    "Medium": medium_button,
    "Hard": hard_button,
}


def change_difficulty(new_difficulty):

    global difficulty
    global original_board
    global board
    global selected_cell
    global step_count
    global backtrack_count
    global active_cell
    global active_number
    global active_action
    global message

    if solving or mode != "PLAY":
        return

    difficulty = new_difficulty
    original_board, board = get_play_puzzle(difficulty)

    selected_cell = None
    step_count = 0
    backtrack_count = 0
    active_cell = None
    active_number = None
    active_action = None

    reset_play_tracking()
    message = f"{difficulty} puzzle loaded. Timer reset."


def change_mode(new_mode):

    global mode
    global original_board
    global board

    global selected_cell

    global solving
    global paused
    global solver_generator

    global active_cell
    global active_number
    global active_action

    global step_count
    global backtrack_count

    global message

    if solving:
        return

    mode = new_mode

    selected_cell = None

    step_count = 0
    backtrack_count = 0

    active_cell = None
    active_number = None
    active_action = None

    solver_generator = None
    paused = False

    if mode == "PLAY":
        original_board, board = get_play_puzzle(difficulty)
        reset_play_tracking()

        message = (
            "Play Mode: solve the puzzle yourself "
            "or visualize the solution."
        )

    else:
        original_board, board = get_blank_board()

        message = (
            "Solver Mode: enter the given clues "
            "from your Sudoku puzzle."
        )

# drawing

def draw_title():
    title = title_font.render(
        "SUDOKU",
        True,
        THICK_GRID,
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, 25)
        ),
    )

    subtitle = subtitle_font.render(
        "Solver & Backtracking Visualizer",
        True,
        GRID_COLOR,
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(
            center=(WIDTH // 2, 57)
        ),
    )


def draw_mode_buttons():

    if mode == "PLAY":
        play_color = BUTTON_DARK
        solver_color = BUTTON_AQUA

    else:
        play_color = BUTTON_AQUA
        solver_color = BUTTON_DARK

    pygame.draw.rect(
        screen,
        play_color,
        play_mode_button,
        border_radius=15,
    )

    pygame.draw.rect(
        screen,
        solver_color,
        solver_mode_button,
        border_radius=15,
    )

    play_text = small_button_font.render(
        "PLAY",
        True,
        WHITE,
    )

    solver_text = small_button_font.render(
        "SOLVER",
        True,
        WHITE,
    )

    screen.blit(
        play_text,
        play_text.get_rect(
            center=play_mode_button.center
        ),
    )

    screen.blit(
        solver_text,
        solver_text.get_rect(
            center=solver_mode_button.center
        ),
    )


def draw_difficulty_buttons():

    if mode != "PLAY":
        return

    for level, rect in difficulty_buttons.items():
        selected = difficulty == level
        color = BUTTON_DARK if selected else BUTTON_AQUA

        pygame.draw.rect(
            screen,
            color,
            rect,
            border_radius=14,
        )

        pygame.draw.rect(
            screen,
            THICK_GRID,
            rect,
            width=2 if selected else 1,
            border_radius=14,
        )

        text = small_button_font.render(
            level.upper(),
            True,
            WHITE,
        )

        screen.blit(
            text,
            text.get_rect(center=rect.center),
        )


def get_cell_color(row, col):

    color = CELL_COLOR

    if selected_cell is not None and not solving:

        selected_row, selected_col = selected_cell

        same_row = row == selected_row
        same_col = col == selected_col

        same_box = (
            row // 3 == selected_row // 3
            and col // 3 == selected_col // 3
        )

        if same_row or same_col or same_box:
            color = RELATED_COLOR

        if (
            row == selected_row
            and col == selected_col
        ):
            color = SELECTED_COLOR

    if (
        wrong_cell == (row, col)
        and pygame.time.get_ticks() < wrong_cell_until
    ):
        color = BACKTRACK_COLOR

    if active_cell == (row, col):

        if active_action == "place":
            color = SUCCESS_COLOR

        elif active_action == "backtrack":
            color = BACKTRACK_COLOR

    return color


def draw_board():

    for row in range(9):

        for col in range(9):

            x = GRID_X + col * CELL_SIZE
            y = GRID_Y + row * CELL_SIZE

            rect = pygame.Rect(
                x,
                y,
                CELL_SIZE,
                CELL_SIZE,
            )

            pygame.draw.rect(
                screen,
                get_cell_color(row, col),
                rect,
            )

            value = board[row][col]


            if value != 0:

                if original_board[row][col] != 0:
                    color = GIVEN_NUMBER

                elif mode == "PLAY" and (row, col) in hint_cells:
                    color = HINT_NUMBER

                else:
                    color = USER_NUMBER

                text = number_font.render(
                    str(value),
                    True,
                    color,
                )

                screen.blit(
                    text,
                    text.get_rect(
                        center=rect.center
                    ),
                )


            if value == 0:

                if mode == "PLAY" and not solving:
                    candidates = sorted(player_notes[row][col])
                else:
                    candidates = get_candidates(board, row, col)

                for candidate in candidates:

                    mini_row = (candidate - 1) // 3
                    mini_col = (candidate - 1) % 3

                    mini_x = (
                        x
                        + mini_col * (CELL_SIZE / 3)
                        + CELL_SIZE / 6
                    )

                    mini_y = (
                        y
                        + mini_row * (CELL_SIZE / 3)
                        + CELL_SIZE / 6
                    )

                    candidate_text = candidate_font.render(
                        str(candidate),
                        True,
                        GRID_COLOR,
                    )

                    screen.blit(
                        candidate_text,
                        candidate_text.get_rect(
                            center=(int(mini_x), int(mini_y))
                        ),
                    )


            if (
                active_cell == (row, col)
                and active_action == "backtrack"
            ):

                ghost = number_font.render(
                    str(active_number),
                    True,
                    ERROR_COLOR,
                )

                screen.blit(
                    ghost,
                    ghost.get_rect(
                        center=rect.center
                    ),
                )


    for i in range(10):

        if i % 3 == 0:
            width = 4
            color = THICK_GRID

        else:
            width = 1
            color = GRID_COLOR

        pygame.draw.line(
            screen,
            color,
            (
                GRID_X + i * CELL_SIZE,
                GRID_Y,
            ),
            (
                GRID_X + i * CELL_SIZE,
                GRID_Y + GRID_SIZE,
            ),
            width,
        )

        pygame.draw.line(
            screen,
            color,
            (
                GRID_X,
                GRID_Y + i * CELL_SIZE,
            ),
            (
                GRID_X + GRID_SIZE,
                GRID_Y + i * CELL_SIZE,
            ),
            width,
        )


def draw_status():

    text = status_font.render(
        message,
        True,
        TEXT_COLOR,
    )

    screen.blit(
        text,
        text.get_rect(
            center=(WIDTH // 2, 625)
        ),
    )

    if mode == "PLAY" and not solving:
        elapsed = format_time(get_elapsed_seconds())

        stats_text = (
            f"{difficulty.upper()}   "
            f"TIME: {elapsed}   "
            f"MISTAKES: {mistakes}   "
            f"HINTS: {hints_remaining}"
        )
    else:
        stats_text = (
            f"STEPS: {step_count}        "
            f"BACKTRACKS: {backtrack_count}"
        )

    stats = stats_font.render(
        stats_text,
        True,
        THICK_GRID,
    )

    screen.blit(
        stats,
        stats.get_rect(
            center=(WIDTH // 2, 655)
        ),
    )


slow_button = pygame.Rect(
    250,
    675,
    75,
    34,
)

normal_button = pygame.Rect(
    335,
    675,
    90,
    34,
)

fast_button = pygame.Rect(
    435,
    675,
    75,
    34,
)


def draw_speed_button(rect, label):

    if speed_mode == label:
        color = BUTTON_DARK

    else:
        color = BUTTON_AQUA

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=14,
    )

    text = small_button_font.render(
        label,
        True,
        WHITE,
    )

    screen.blit(
        text,
        text.get_rect(
            center=rect.center
        ),
    )


def draw_speed_controls():

    if mode == "PLAY" and not solving:
        return

    label = status_font.render(
        "Speed:",
        True,
        TEXT_COLOR,
    )

    screen.blit(
        label,
        label.get_rect(
            midright=(238, 692)
        ),
    )

    draw_speed_button(
        slow_button,
        "Slow",
    )

    draw_speed_button(
        normal_button,
        "Normal",
    )

    draw_speed_button(
        fast_button,
        "Fast",
    )


def draw_play_tools_label():

    if mode != "PLAY" or solving:
        return

    notes_state = "ON" if notes_mode else "OFF"
    label = status_font.render(
        f"Hints: {hints_remaining}/3     Notes: {notes_state}",
        True,
        TEXT_COLOR,
    )
    screen.blit(label, label.get_rect(center=(WIDTH // 2, 692)))


BUTTON_SIZE = 42
BUTTON_GAP = 7

NUMBER_START_X = 145
NUMBER_START_Y = 725


def create_number_buttons():

    buttons = []
    number = 1

    for row in range(3):

        for col in range(3):

            x = (
                NUMBER_START_X
                + col
                * (
                    BUTTON_SIZE
                    + BUTTON_GAP
                )
            )

            y = (
                NUMBER_START_Y
                + row
                * (
                    BUTTON_SIZE
                    + BUTTON_GAP
                )
            )

            rect = pygame.Rect(
                x,
                y,
                BUTTON_SIZE,
                BUTTON_SIZE,
            )

            buttons.append(
                (number, rect)
            )

            number += 1

    return buttons


number_buttons = create_number_buttons()


def draw_number_buttons():

    for number, rect in number_buttons:

        if number % 2 == 0:
            color = BUTTON_AQUA

        else:
            color = BUTTON_BLUE

        pygame.draw.rect(
            screen,
            color,
            rect,
            border_radius=14,
        )

        text = button_font.render(
            str(number),
            True,
            WHITE,
        )

        screen.blit(
            text,
            text.get_rect(
                center=rect.center
            ),
        )


solve_button = pygame.Rect(
    345,
    725,
    210,
    44,
)

step_button = pygame.Rect(
    345,
    779,
    100,
    38,
)

pause_button = pygame.Rect(
    455,
    779,
    100,
    38,
)

clear_cell_button = pygame.Rect(
    345,
    827,
    100,
    38,
)

bottom_button = pygame.Rect(
    455,
    827,
    100,
    38,
)


def draw_action_button(
    rect,
    text,
    color,
):

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=16,
    )

    label = small_button_font.render(
        text,
        True,
        WHITE,
    )

    screen.blit(
        label,
        label.get_rect(
            center=rect.center
        ),
    )


def draw_action_buttons():

    draw_action_button(
        solve_button,
        "Visualize Solve",
        BUTTON_BLUE,
    )

    if mode == "PLAY" and not solving:
        hint_text = f"HINT {hints_remaining}" if hints_remaining > 0 else "NO HINTS"
        hint_color = BUTTON_DARK if hints_remaining > 0 else BUTTON_DISABLED

        draw_action_button(
            step_button,
            hint_text,
            hint_color,
        )

        notes_text = "NOTES ON" if notes_mode else "NOTES OFF"
        notes_color = BUTTON_DARK if notes_mode else BUTTON_AQUA

        draw_action_button(
            pause_button,
            notes_text,
            notes_color,
        )

    else:
        draw_action_button(
            step_button,
            "STEP",
            BUTTON_DARK,
        )

        if solving:
            pause_text = "Resume" if paused else "Pause"
            pause_color = BUTTON_AQUA
        else:
            pause_text = "Pause"
            pause_color = BUTTON_DISABLED

        draw_action_button(
            pause_button,
            pause_text,
            pause_color,
        )

    draw_action_button(
        clear_cell_button,
        "Clear Cell",
        BUTTON_AQUA,
    )

    if mode == "PLAY":
        draw_action_button(
            bottom_button,
            "New Puzzle",
            BUTTON_DARK,
        )
    else:
        draw_action_button(
            bottom_button,
            "Clear Board",
            BUTTON_DARK,
        )

# controls

def get_clicked_cell(
    mouse_x,
    mouse_y,
):

    if (
        GRID_X <= mouse_x < GRID_X + GRID_SIZE
        and
        GRID_Y <= mouse_y < GRID_Y + GRID_SIZE
    ):

        col = (
            mouse_x - GRID_X
        ) // CELL_SIZE

        row = (
            mouse_y - GRID_Y
        ) // CELL_SIZE

        return row, col

    return None


def enter_number(number):

    global message
    global mistakes
    global wrong_cell
    global wrong_cell_until
    global game_end_time

    if solving:
        return

    if selected_cell is None:
        return

    row, col = selected_cell

    if (
        mode == "PLAY"
        and original_board[row][col] != 0
    ):
        message = (
            "That number is part "
            "of the original puzzle."
        )
        return

    if mode == "PLAY":
        if game_end_time is not None:
            return

        if (row, col) in hint_cells:
            message = "That value was revealed by a hint and stays locked."
            return

        if notes_mode:
            if board[row][col] != 0:
                message = "Clear the cell before adding pencil notes."
                return

            valid_candidates = get_candidates(board, row, col)
            if number not in valid_candidates:
                message = f"{number} is not a valid candidate for this cell."
                return

            if number in player_notes[row][col]:
                player_notes[row][col].remove(number)
                message = f"Removed note {number}."
            else:
                player_notes[row][col].add(number)
                message = f"Added note {number}."
            return

        correct_number = solution_board[row][col]

        if number != correct_number:
            mistakes += 1
            wrong_cell = (row, col)
            wrong_cell_until = pygame.time.get_ticks() + 500
            message = (
                f"Incorrect: {number} does not belong here. "
                f"Mistakes: {mistakes}"
            )
            return

        board[row][col] = number
        player_notes[row][col].clear()
        remove_peer_notes(row, col, number)
        wrong_cell = None

        if board == solution_board:
            game_end_time = pygame.time.get_ticks()
            elapsed = format_time(get_elapsed_seconds())
            message = (
                f"Puzzle complete! {elapsed} | "
                f"{mistakes} mistake(s)"
            )
        else:
            message = (
                f"Correct! Entered {number} at row {row + 1}, "
                f"column {col + 1}."
            )

        return

    board[row][col] = number
    message = (
        f"Added clue {number} at row {row + 1}, "
        f"column {col + 1}."
    )


def clear_selected():

    global message

    if solving:
        return

    if selected_cell is None:
        return

    row, col = selected_cell

    if (
        mode == "PLAY"
        and original_board[row][col] != 0
    ):

        message = (
            "Original puzzle clues "
            "cannot be deleted."
        )
        return

    if mode == "PLAY" and (row, col) in hint_cells:
        message = "Hinted cells stay revealed."
        return

    if mode == "PLAY" and player_notes[row][col]:
        player_notes[row][col].clear()
        message = "Notes cleared."
        return

    board[row][col] = 0

    message = "Cell cleared."


def clear_solver_board():

    global original_board
    global board
    global selected_cell

    global step_count
    global backtrack_count

    global message

    original_board, board = get_blank_board()

    selected_cell = None

    step_count = 0
    backtrack_count = 0

    message = (
        "Board cleared. "
        "Enter another Sudoku."
    )


def new_play_puzzle():

    global original_board
    global board
    global selected_cell

    global step_count
    global backtrack_count

    global message

    original_board, board = get_play_puzzle(difficulty)

    selected_cell = None

    step_count = 0
    backtrack_count = 0

    reset_play_tracking()
    message = f"New {difficulty} puzzle loaded. Timer reset."


def count_numbers(board_to_count):

    total = 0

    for row in board_to_count:

        for number in row:

            if number != 0:
                total += 1

    return total

# solver

def start_solver(start_paused=False):

    global solving
    global paused
    global solver_generator

    global step_count
    global backtrack_count

    global active_cell
    global active_number
    global active_action

    global message
    global selected_cell
    global original_board
    global game_end_time
    global notes_mode

    if solving:
        return

    if mode == "SOLVER":

        if count_numbers(board) == 0:

            message = (
                "Enter your Sudoku "
                "clues first."
            )

            return

    if not board_is_valid(board):

        message = (
            "Invalid puzzle! "
            "A row, column or 3x3 box "
            "has duplicates."
        )

        return

    if mode == "SOLVER":
        # keep the clues the user entered
        original_board = deepcopy(board)

    if mode == "PLAY" and game_end_time is None:
        game_end_time = pygame.time.get_ticks()
        notes_mode = False

    solver_generator = solve_visual(board)

    solving = True
    paused = start_paused

    step_count = 0
    backtrack_count = 0

    active_cell = None
    active_number = None
    active_action = None

    selected_cell = None

    if mode == "SOLVER":

        message = (
            "Solving the puzzle "
            "you entered..."
        )

    else:

        message = (
            "Computer is finishing "
            "the current puzzle..."
        )


def step_solver():

    global paused

    if not solving:
        start_solver(start_paused=True)

    if not solving:
        return

    # stay paused between manual steps
    paused = True
    advance_solver()


def advance_solver():

    global solving

    global active_cell
    global active_number
    global active_action

    global step_count
    global backtrack_count

    global message

    try:

        action, row, col, number = next(
            solver_generator
        )

        step_count += 1

        active_cell = (row, col)
        active_number = number
        active_action = action

        if action == "place":

            message = (
                f"Placing {number} "
                f"at row {row + 1}, "
                f"column {col + 1}"
            )

            # stop on the final move so STEP doesn't need an extra click
            if all(value != 0 for board_row in board for value in board_row):
                solving = False
                message = (
                    f"Solved! {step_count} steps | "
                    f"{backtrack_count} backtracks"
                )
                return

        elif action == "backtrack":

            backtrack_count += 1

            message = (
                f"Dead end -> removing {number} "
                f"from row {row + 1}, "
                f"column {col + 1}"
            )

    except StopIteration as result:

        solving = False

        active_cell = None
        active_number = None
        active_action = None

        if result.value:

            message = (
                f"Solved! "
                f"{step_count} steps | "
                f"{backtrack_count} backtracks"
            )

        else:

            message = (
                "This puzzle has no solution."
            )

# main loop

async def main():
    global selected_cell
    global paused
    global message
    global speed_mode
    global last_solver_update

    running = True

    while running:


        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False


            if event.type == pygame.MOUSEBUTTONDOWN:


                if play_mode_button.collidepoint(
                    event.pos
                ):
                    change_mode("PLAY")

                elif solver_mode_button.collidepoint(
                    event.pos
                ):
                    change_mode("SOLVER")


                if mode == "PLAY" and not solving:
                    for level, rect in difficulty_buttons.items():
                        if rect.collidepoint(event.pos):
                            change_difficulty(level)
                            break


                if not solving:

                    clicked_cell = get_clicked_cell(
                        *event.pos
                    )

                    if clicked_cell is not None:
                        selected_cell = clicked_cell


                if not solving:

                    for number, rect in number_buttons:

                        if rect.collidepoint(
                            event.pos
                        ):
                            enter_number(number)


                if solve_button.collidepoint(
                    event.pos
                ):
                    start_solver()


                if step_button.collidepoint(event.pos):
                    if mode == "PLAY" and not solving:
                        use_hint()
                    else:
                        step_solver()


                if pause_button.collidepoint(event.pos):
                    if mode == "PLAY" and not solving:
                        toggle_notes_mode()
                    elif solving:
                        paused = not paused

                        if paused:
                            message = "Solver paused."
                        else:
                            message = "Solver resumed."


                if clear_cell_button.collidepoint(
                    event.pos
                ):
                    clear_selected()


                if bottom_button.collidepoint(
                    event.pos
                ):

                    if not solving:

                        if mode == "PLAY":
                            new_play_puzzle()

                        else:
                            clear_solver_board()


                if mode == "SOLVER" or solving:
                    if slow_button.collidepoint(event.pos):
                        speed_mode = "Slow"
                    elif normal_button.collidepoint(event.pos):
# solver speed

                        speed_mode = "Normal"
                    elif fast_button.collidepoint(event.pos):
                        speed_mode = "Fast"


            if event.type == pygame.KEYDOWN:


                if event.key == pygame.K_SPACE:

                    if solving:
                        paused = not paused

                if event.key == pygame.K_s and mode == "SOLVER":
                    step_solver()

                if event.key == pygame.K_h and mode == "PLAY":
                    use_hint()

                if event.key == pygame.K_n and mode == "PLAY":
                    toggle_notes_mode()


                if not solving:

                    if event.key == pygame.K_1:
                        enter_number(1)

                    elif event.key == pygame.K_2:
                        enter_number(2)

                    elif event.key == pygame.K_3:
                        enter_number(3)

                    elif event.key == pygame.K_4:
                        enter_number(4)

                    elif event.key == pygame.K_5:
                        enter_number(5)

                    elif event.key == pygame.K_6:
                        enter_number(6)

                    elif event.key == pygame.K_7:
                        enter_number(7)

                    elif event.key == pygame.K_8:
                        enter_number(8)

                    elif event.key == pygame.K_9:
                        enter_number(9)

                    elif event.key in [
                        pygame.K_BACKSPACE,
                        pygame.K_DELETE,
                    ]:
                        clear_selected()


                    if selected_cell is not None:

                        row, col = selected_cell

                        if event.key == pygame.K_UP:

                            row = max(
                                0,
                                row - 1,
                            )

                        elif event.key == pygame.K_DOWN:

                            row = min(
                                8,
                                row + 1,
                            )

                        elif event.key == pygame.K_LEFT:

                            col = max(
                                0,
                                col - 1,
                            )

                        elif event.key == pygame.K_RIGHT:

                            col = min(
                                8,
                                col + 1,
                            )

                        selected_cell = (
                            row,
                            col,
                        )


        if solving and not paused:

            current_time = pygame.time.get_ticks()

            settings = SPEED_SETTINGS[
                speed_mode
            ]

            delay = settings["delay"]
            steps = settings["steps"]

            if (
                current_time
                - last_solver_update
                >= delay
            ):

                for _ in range(steps):

                    if solving:
                        advance_solver()

                last_solver_update = (
                    current_time
                )


        screen.blit(
            background_image,
            (0, 0),
        )

        draw_title()
        draw_mode_buttons()
        draw_difficulty_buttons()
        draw_board()
        draw_status()
        draw_speed_controls()
        draw_play_tools_label()
        draw_number_buttons()
        draw_action_buttons()

        pygame.display.update()

        clock.tick(60)

        # lets the browser update each frame
        await asyncio.sleep(0)


    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())
