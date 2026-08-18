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


# =========================================================
# INITIALIZE PYGAME
# =========================================================

pygame.init()


# =========================================================
# WINDOW
# =========================================================

WIDTH = 660
HEIGHT = 900

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sudoku Solver & Backtracking Visualizer")

clock = pygame.time.Clock()


# =========================================================
# ASSETS
# =========================================================

ASSETS = Path(__file__).parent / "assets"
FONT_DIR = ASSETS / "fonts"

background_image = pygame.image.load(
    str(ASSETS / "background.png")
).convert()

background_image = pygame.transform.smoothscale(
    background_image,
    (WIDTH, HEIGHT),
)


# =========================================================
# COLORS
# =========================================================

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


# =========================================================
# FONTS
# =========================================================

def load_font(path, size, fallback_name="Arial", bold=False):
    """Load a custom font or fall back to a system font."""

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


# =========================================================
# BOARD LAYOUT
# =========================================================

GRID_SIZE = 450
CELL_SIZE = GRID_SIZE // 9

GRID_X = (WIDTH - GRID_SIZE) // 2
GRID_Y = 160


# =========================================================
# GAME MODE
# =========================================================

mode = "PLAY"

# Selected Play Mode difficulty.
difficulty = "Medium"


# =========================================================
# PLAY MODE HELPERS
# =========================================================

def build_solution(puzzle):
    """Return a solved copy of a Play Mode puzzle."""

    solved_board = deepcopy(puzzle)
    generator = solve_visual(solved_board)

    # Exhaust the visual solver generator. It mutates
    # solved_board until the completed solution remains.
    for _ in generator:
        pass

    return solved_board


# =========================================================
# CREATE INITIAL BOARD
# =========================================================

original_board, board = get_play_puzzle(difficulty)
solution_board = build_solution(original_board)


# =========================================================
# GAME STATE
# =========================================================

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

# Play Mode tracking
mistakes = 0
game_start_time = pygame.time.get_ticks()
game_end_time = None
wrong_cell = None
wrong_cell_until = 0

# Play Mode help tools
hints_remaining = 3
notes_mode = False
player_notes = [[set() for _ in range(9)] for _ in range(9)]
hint_cells = set()


def reset_play_tracking():
    """Reset timer, mistakes, hints and notes for a new Play Mode puzzle."""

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
    """Return the current Play Mode elapsed time in seconds."""

    end_time = game_end_time

    if end_time is None:
        end_time = pygame.time.get_ticks()

    return max(0, (end_time - game_start_time) // 1000)


def format_time(total_seconds):
    """Format elapsed seconds as MM:SS."""

    minutes = total_seconds // 60
    seconds = total_seconds % 60

    return f"{minutes:02d}:{seconds:02d}"


def remove_peer_notes(row, col, number):
    """Remove a solved number from notes in the same row, column and box."""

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
    """Toggle manual pencil notes in Play Mode."""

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
    """Reveal the correct value of the selected Play Mode cell."""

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


# =========================================================
# SOLVER SPEED
# =========================================================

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


# =========================================================
# MODE BUTTONS
# =========================================================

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

# Difficulty gets its own centered row so the header does not feel cramped.
easy_button = pygame.Rect(196, 120, 84, 30)
medium_button = pygame.Rect(288, 120, 84, 30)
hard_button = pygame.Rect(380, 120, 84, 30)

difficulty_buttons = {
    "Easy": easy_button,
    "Medium": medium_button,
    "Hard": hard_button,
}


def change_difficulty(new_difficulty):
    """Change Play Mode difficulty and immediately load a new puzzle."""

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
    """Switch between Play Mode and Solver Mode."""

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


# =========================================================
# DRAW TITLE
# =========================================================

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


# =========================================================
# DRAW MODE BUTTONS
# =========================================================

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


# =========================================================
# DRAW DIFFICULTY BUTTONS
# =========================================================

def draw_difficulty_buttons():
    """Draw a centered Easy / Medium / Hard segmented control."""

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

        # A subtle outline makes the three choices read as one control.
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


# =========================================================
# CELL COLOR
# =========================================================

def get_cell_color(row, col):
    """Determine the background color for a Sudoku cell."""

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


# =========================================================
# DRAW BOARD
# =========================================================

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

            # -------------------------------------------------
            # DRAW NUMBER
            # -------------------------------------------------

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

            # -------------------------------------------------
            # DRAW AUTOMATIC CANDIDATE NOTES
            # -------------------------------------------------

            if value == 0:

                if mode == "PLAY" and not solving:
                    candidates = sorted(player_notes[row][col])
                else:
                    # Solver Mode keeps the automatic candidate display.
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

            # -------------------------------------------------
            # SHOW REMOVED NUMBER DURING BACKTRACK
            # -------------------------------------------------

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

    # ---------------------------------------------------------
    # DRAW GRID LINES
    # ---------------------------------------------------------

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


# =========================================================
# STATUS DISPLAY
# =========================================================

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

        notes_label = "NOTES ON" if notes_mode else "NOTES OFF"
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


# =========================================================
# SPEED CONTROLS
# =========================================================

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
    """Show compact Play Mode help where solver speed controls normally live."""

    if mode != "PLAY" or solving:
        return

    notes_state = "ON" if notes_mode else "OFF"
    label = status_font.render(
        f"Hints: {hints_remaining}/3     Notes: {notes_state}",
        True,
        TEXT_COLOR,
    )
    screen.blit(label, label.get_rect(center=(WIDTH // 2, 692)))


# =========================================================
# NUMBER PAD
# =========================================================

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


# =========================================================
# ACTION BUTTONS
# =========================================================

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
        # Solver Mode keeps STEP for one-action-at-a-time visualization.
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


# =========================================================
# INTERACTION
# =========================================================

def get_clicked_cell(
    mouse_x,
    mouse_y,
):
    """Convert a mouse click into a board row and column."""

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
    """Enter a number into the selected Sudoku cell."""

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
        # Stop accepting moves after the player has completed the puzzle.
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

    # Solver Mode accepts clues as entered, then validates the
    # board when the visual solver is started.
    board[row][col] = number
    message = (
        f"Added clue {number} at row {row + 1}, "
        f"column {col + 1}."
    )


def clear_selected():
    """Clear the currently selected cell."""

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
    """Reset Solver Mode to a blank board."""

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
    """Load another random Play Mode puzzle."""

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
    """Count the filled cells in a board."""

    total = 0

    for row in board_to_count:

        for number in row:

            if number != 0:
                total += 1

    return total


# =========================================================
# SOLVER CONTROL
# =========================================================

def start_solver(start_paused=False):
    """Prepare and start the visual Sudoku solver.

    When start_paused is True, the solver is initialized for manual
    stepping and will not advance until STEP is pressed again.
    """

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

    # Solver Mode requires at least one clue.
    if mode == "SOLVER":

        if count_numbers(board) == 0:

            message = (
                "Enter your Sudoku "
                "clues first."
            )

            return

    # Reject invalid boards before solving.
    if not board_is_valid(board):

        message = (
            "Invalid puzzle! "
            "A row, column or 3x3 box "
            "has duplicates."
        )

        return

    # Preserve the entered clues.
    if mode == "SOLVER":
        original_board = deepcopy(board)

    # Using the visual solver ends the manual Play Mode timer.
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
    """Advance exactly one placement/backtrack action per click."""

    global paused

    # If the solver has not started yet, initialize it in a paused state.
    if not solving:
        start_solver(start_paused=True)

    if not solving:
        # start_solver may reject an empty/invalid Solver Mode board.
        return

    # Manual stepping always leaves the solver paused between clicks.
    paused = True
    advance_solver()


def advance_solver():
    """Advance the solver generator by one visual step."""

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

            # A full valid board means the final move solved the puzzle.
            # This lets STEP finish on the last actual move instead of
            # requiring one extra click just to detect StopIteration.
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


# =========================================================
# MAIN GAME LOOP
# =========================================================

async def main():
    global selected_cell
    global paused
    global message
    global speed_mode
    global last_solver_update

    running = True

    while running:

    # -----------------------------------------------------
    # EVENTS
    # -----------------------------------------------------
    
        for event in pygame.event.get():
    
            if event.type == pygame.QUIT:
                running = False
    
            # =================================================
            # MOUSE INPUT
            # =================================================
    
            if event.type == pygame.MOUSEBUTTONDOWN:
    
                # ---------------------------------------------
                # MODE BUTTONS
                # ---------------------------------------------
    
                if play_mode_button.collidepoint(
                    event.pos
                ):
                    change_mode("PLAY")
    
                elif solver_mode_button.collidepoint(
                    event.pos
                ):
                    change_mode("SOLVER")
    
                # ---------------------------------------------
                # DIFFICULTY
                # ---------------------------------------------
    
                if mode == "PLAY" and not solving:
                    for level, rect in difficulty_buttons.items():
                        if rect.collidepoint(event.pos):
                            change_difficulty(level)
                            break
    
                # ---------------------------------------------
                # BOARD CLICK
                # ---------------------------------------------
    
                if not solving:
    
                    clicked_cell = get_clicked_cell(
                        *event.pos
                    )
    
                    if clicked_cell is not None:
                        selected_cell = clicked_cell
    
                # ---------------------------------------------
                # NUMBER BUTTONS
                # ---------------------------------------------
    
                if not solving:
    
                    for number, rect in number_buttons:
    
                        if rect.collidepoint(
                            event.pos
                        ):
                            enter_number(number)
    
                # ---------------------------------------------
                # SOLVE
                # ---------------------------------------------
    
                if solve_button.collidepoint(
                    event.pos
                ):
                    start_solver()
    
                # ---------------------------------------------
                # HINT IN PLAY / SINGLE STEP IN SOLVER
                # ---------------------------------------------
    
                if step_button.collidepoint(event.pos):
                    if mode == "PLAY" and not solving:
                        use_hint()
                    else:
                        step_solver()
    
                # ---------------------------------------------
                # NOTES IN PLAY / PAUSE IN SOLVER
                # ---------------------------------------------
    
                if pause_button.collidepoint(event.pos):
                    if mode == "PLAY" and not solving:
                        toggle_notes_mode()
                    elif solving:
                        paused = not paused
    
                        if paused:
                            message = "Solver paused."
                        else:
                            message = "Solver resumed."
    
                # ---------------------------------------------
                # CLEAR CELL
                # ---------------------------------------------
    
                if clear_cell_button.collidepoint(
                    event.pos
                ):
                    clear_selected()
    
                # ---------------------------------------------
                # NEW PUZZLE / CLEAR BOARD
                # ---------------------------------------------
    
                if bottom_button.collidepoint(
                    event.pos
                ):
    
                    if not solving:
    
                        if mode == "PLAY":
                            new_play_puzzle()
    
                        else:
                            clear_solver_board()
    
                # ---------------------------------------------
                # SPEED
                # ---------------------------------------------
    
                if mode == "SOLVER" or solving:
                    if slow_button.collidepoint(event.pos):
                        speed_mode = "Slow"
                    elif normal_button.collidepoint(event.pos):
                        speed_mode = "Normal"
                    elif fast_button.collidepoint(event.pos):
                        speed_mode = "Fast"
    
            # =================================================
            # KEYBOARD INPUT
            # =================================================
    
            if event.type == pygame.KEYDOWN:
    
                # ---------------------------------------------
                # SPACE = PAUSE / RESUME
                # ---------------------------------------------
    
                if event.key == pygame.K_SPACE:
    
                    if solving:
                        paused = not paused
    
                # S = exactly one solver step in Solver Mode.
                if event.key == pygame.K_s and mode == "SOLVER":
                    step_solver()
    
                # Play Mode shortcuts: H = hint, N = notes.
                if event.key == pygame.K_h and mode == "PLAY":
                    use_hint()
    
                if event.key == pygame.K_n and mode == "PLAY":
                    toggle_notes_mode()
    
                # ---------------------------------------------
                # GAME INPUT
                # ---------------------------------------------
    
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
    
                    # -----------------------------------------
                    # ARROW KEY NAVIGATION
                    # -----------------------------------------
    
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
    
        # =====================================================
        # UPDATE SOLVER
        # =====================================================
    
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
    
        # =====================================================
        # DRAW
        # =====================================================
    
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

        await asyncio.sleep(0)
    
    # =========================================================
    # CLEAN EXIT
    # =========================================================
    
    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())
