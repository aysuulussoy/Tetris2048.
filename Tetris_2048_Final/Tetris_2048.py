import lib.stddraw as stddraw
from lib.picture import Picture
from lib.color import Color
import os
from game_grid import GameGrid
from tetromino import Tetromino
import random
from point import Point

GRID_HEIGHT = 20
GRID_WIDTH = 12
SIDE_PANEL_WIDTH = 5
GAME_SPEED = 150

def draw_next_piece(tetromino, panel_x, panel_y):
    stddraw.setPenColor(Color(100, 100, 100))
    stddraw.filledRectangle(panel_x - 1, panel_y - 4, 4, 4)
    tiles, _ = tetromino.get_min_bounded_tile_matrix(True)
    if tiles is not None:
        n_rows = len(tiles)
        n_cols = len(tiles[0])
        for row in range(n_rows):
            for col in range(n_cols):
                if tiles[row][col] is not None:
                    x = panel_x + (1.5 - n_cols / 2) + col
                    y = panel_y - (2.5 - n_rows / 2) - row
                    tiles[row][col].draw(Point(x, y))

def draw_score(score, panel_x, panel_y):
    stddraw.setPenColor(Color(100, 100, 100))
    stddraw.filledRectangle(panel_x, panel_y - 2, 3, 2)
    stddraw.setPenColor(Color(255, 255, 255))
    stddraw.setFontFamily("Arial")
    stddraw.setFontSize(20)
    stddraw.boldText(panel_x + 1.5, panel_y - 0.5, "SCORE")
    stddraw.setFontSize(18)
    stddraw.boldText(panel_x + 1.5, panel_y - 1.5, str(score))

def draw_controls(panel_x, panel_y):
    stddraw.setPenColor(Color(100, 100, 100))
    stddraw.filledRectangle(panel_x, panel_y - 3, 3, 3)
    stddraw.setPenColor(Color(255, 255, 255))
    stddraw.setFontFamily("Arial")
    stddraw.setFontSize(18)
    stddraw.text(panel_x + 1.5, panel_y - 1, "Pause: P")
    stddraw.text(panel_x + 1.5, panel_y - 2, "Restart: R")

def display_game_menu():
    background_color = Color(42, 69, 99)
    button_color = Color(25, 255, 228)
    text_color = Color(31, 160, 239)
    stddraw.clear(background_color)
    try:
        current_dir = os.path.dirname(os.path.realpath(__file__))
        img_file = os.path.join(current_dir, "images", "menu_image.png")
        if os.path.exists(img_file):
            image_to_display = Picture(img_file)
            stddraw.picture(image_to_display, (GRID_WIDTH - 1) / 2, GRID_HEIGHT - 7)
    except Exception as e:
        print(f"Menu image error: {e}")
    button_w, button_h = GRID_WIDTH - 1.5, 2
    button_blc_x = (GRID_WIDTH - 1) / 2 - button_w / 2
    button_blc_y = 4
    stddraw.setPenColor(button_color)
    stddraw.filledRectangle(button_blc_x, button_blc_y, button_w, button_h)
    stddraw.setFontFamily("Arial")
    stddraw.setFontSize(25)
    stddraw.setPenColor(text_color)
    stddraw.text((GRID_WIDTH - 1) / 2, 5, "Click Here to Start the Game")
    while True:
        stddraw.show(50)
        if stddraw.mousePressed():
            mouse_x, mouse_y = stddraw.mouseX(), stddraw.mouseY()
            if (button_blc_x <= mouse_x <= button_blc_x + button_w and
                button_blc_y <= mouse_y <= button_blc_y + button_h):
                break

def open_end_screen(score, won):
    stddraw.clear(Color(30, 30, 30))
    stddraw.setFontFamily("Arial")
    stddraw.setFontSize(40)
    if won:
        stddraw.setPenColor(Color(0, 255, 0))
        stddraw.boldText(GRID_WIDTH / 2, GRID_HEIGHT / 2 + 2, "Congrats!")
        stddraw.setFontSize(30)
        stddraw.text(GRID_WIDTH / 2, GRID_HEIGHT / 2 + 0.5, "You reached 2048!")
    else:
        stddraw.setPenColor(Color(255, 0, 0))
        stddraw.boldText(GRID_WIDTH / 2, GRID_HEIGHT / 2 + 2, "GAME OVER")
    stddraw.setFontSize(28)
    stddraw.setPenColor(Color(255, 255, 255))
    stddraw.text(GRID_WIDTH / 2, GRID_HEIGHT / 2 - 1, f"Score: {score}")
    stddraw.show()
    stddraw.pause(3000)

def create_tetromino():
    shapes = ['I', 'O', 'Z', 'S', 'T', 'L', 'J']
    return Tetromino(random.choice(shapes))

def start():
    stddraw.setCanvasSize(40 * (GRID_WIDTH + SIDE_PANEL_WIDTH), 40 * GRID_HEIGHT)
    stddraw.setXscale(-0.5, GRID_WIDTH + SIDE_PANEL_WIDTH - 0.5)
    stddraw.setYscale(-0.5, GRID_HEIGHT - 0.5)
    Tetromino.grid_height = GRID_HEIGHT
    Tetromino.grid_width = GRID_WIDTH
    display_game_menu()

    grid = GameGrid(GRID_HEIGHT, GRID_WIDTH)
    current_tetromino = create_tetromino()
    next_tetromino = create_tetromino()
    grid.current_tetromino = current_tetromino
    paused = False

    while True:
        if stddraw.hasNextKeyTyped():
            key = stddraw.nextKeyTyped()
            if key == "left" and not paused:
                current_tetromino.move("left", grid)
            elif key == "right" and not paused:
                current_tetromino.move("right", grid)
            elif key == "down" and not paused:
                current_tetromino.move("down", grid)
            elif key == "up" and not paused:
                current_tetromino.rotate(grid)
            elif key == "p":
                paused = not paused
            elif key == "r":
                grid = GameGrid(GRID_HEIGHT, GRID_WIDTH)
                current_tetromino = create_tetromino()
                next_tetromino = create_tetromino()
                grid.current_tetromino = current_tetromino
                paused = False
            stddraw.clearKeysTyped()

        if not paused:
            if not current_tetromino.move("down", grid):
                tiles, pos = current_tetromino.get_min_bounded_tile_matrix(True)
                game_over = grid.update_grid(tiles, pos)
                if grid.has_2048_tile():
                    open_end_screen(grid.score, True)
                    break
                if game_over:
                    open_end_screen(grid.score, False)
                    break
                current_tetromino = next_tetromino
                next_tetromino = create_tetromino()
                grid.current_tetromino = current_tetromino

        stddraw.clear(Color(70, 70, 70))
        grid.display()
        stddraw.setPenColor(Color(50, 50, 50))
        stddraw.filledRectangle(GRID_WIDTH - 0.5, -0.5, SIDE_PANEL_WIDTH, GRID_HEIGHT)
        next_piece_x = GRID_WIDTH + 1.5
        draw_next_piece(next_tetromino, next_piece_x, GRID_HEIGHT - 4)
        draw_score(grid.score, next_piece_x, GRID_HEIGHT - 10)
        draw_controls(next_piece_x, GRID_HEIGHT - 15)
        stddraw.show(GAME_SPEED)

if __name__ == '__main__':
    start()
