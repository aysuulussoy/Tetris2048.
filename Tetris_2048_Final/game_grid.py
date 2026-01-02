import lib.stddraw as stddraw
from lib.color import Color
from point import Point
from tile import Tile
import numpy as np

class GameGrid:
    def __init__(self, grid_h, grid_w):
        self.grid_height = grid_h
        self.grid_width = grid_w
        self.tile_matrix = np.full((grid_h, grid_w), None)
        self.current_tetromino = None
        self.game_over = False
        self.score = 0
        self.empty_cell_color = Color(187, 173, 160)
        self.line_color = Color(150, 150, 150)
        self.boundary_color = Color(150, 150, 150)
        self.line_thickness = 0.002
        self.box_thickness = 10 * self.line_thickness

    def display(self):
        stddraw.setPenColor(self.empty_cell_color)
        stddraw.filledRectangle(-0.5, -0.5, self.grid_width, self.grid_height)
        for row in range(self.grid_height):
            for col in range(self.grid_width):
                if self.tile_matrix[row][col] is not None:
                    self.tile_matrix[row][col].draw(Point(col, row))
        stddraw.setPenColor(self.line_color)
        stddraw.setPenRadius(self.line_thickness)
        for x in np.arange(-0.5, self.grid_width - 0.5, 1):
            stddraw.line(x, -0.5, x, self.grid_height - 0.5)
        for y in np.arange(-0.5, self.grid_height - 0.5, 1):
            stddraw.line(-0.5, y, self.grid_width - 0.5, y)
        stddraw.setPenRadius()
        stddraw.setPenColor(self.boundary_color)
        stddraw.setPenRadius(self.box_thickness)
        stddraw.rectangle(-0.5, -0.5, self.grid_width, self.grid_height)
        stddraw.setPenRadius()
        if self.current_tetromino is not None:
            self.current_tetromino.draw()

    def update_grid(self, tiles_to_lock, blc_position):
        self.current_tetromino = None
        n_rows, n_cols = len(tiles_to_lock), len(tiles_to_lock[0])
        for col in range(n_cols):
            for row in range(n_rows):
                if tiles_to_lock[row][col] is not None:
                    pos = Point()
                    pos.x = blc_position.x + col
                    pos.y = blc_position.y + (n_rows - 1) - row
                    if self.is_inside(pos.y, pos.x):
                        self.tile_matrix[pos.y][pos.x] = tiles_to_lock[row][col]
                    else:
                        self.game_over = True

        if not self.game_over:
            while self.merge_tiles():
                self.apply_gravity()
            self.clear_lines()
            self.apply_gravity()
        return self.game_over

    def merge_tiles(self):
        merged = False
        for col in range(self.grid_width):
            for row in range(self.grid_height - 1):
                current = self.tile_matrix[row][col]
                below = self.tile_matrix[row + 1][col]
                if current is not None and below is not None and current.number == below.number:
                    merged_value = current.number * 2
                    self.tile_matrix[row][col] = Tile(merged_value)
                    self.tile_matrix[row + 1][col] = None
                    self.score += merged_value
                    merged = True
        return merged

    def clear_lines(self):
        rows_to_clear = []
        for row in range(self.grid_height):
            if all(self.tile_matrix[row][col] is not None for col in range(self.grid_width)):
                rows_to_clear.append(row)
        for row in reversed(rows_to_clear):
            row_sum = sum(tile.number for tile in self.tile_matrix[row] if tile is not None)
            self.score += row_sum
            for r in range(row, self.grid_height - 1):
                self.tile_matrix[r] = self.tile_matrix[r + 1]
            self.tile_matrix[self.grid_height - 1] = np.full(self.grid_width, None)
        return len(rows_to_clear) > 0

    def apply_gravity(self):
        connected = set()
        for col in range(self.grid_width):
            if self.tile_matrix[0][col] is not None:
                self._mark_connected(0, col, connected)
        moved = True
        while moved:
            moved = False
            for col in range(self.grid_width):
                for row in range(1, self.grid_height):
                    if (self.tile_matrix[row][col] is not None and
                        (row, col) not in connected and
                        self.tile_matrix[row - 1][col] is None):

                        self.tile_matrix[row - 1][col] = self.tile_matrix[row][col]
                        self.tile_matrix[row][col] = None
                        moved = True

    def _mark_connected(self, row, col, connected):
        queue = [(row, col)]
        while queue:
            r, c = queue.pop(0)
            if (r, c) in connected:
                continue
            connected.add((r, c))
            for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nr, nc = r + dr, c + dc
                if (0 <= nr < self.grid_height and
                    0 <= nc < self.grid_width and
                    self.tile_matrix[nr][nc] is not None and
                    (nr, nc) not in connected):
                    queue.append((nr, nc))

    def has_2048_tile(self):
        for row in range(self.grid_height):
            for col in range(self.grid_width):
                tile = self.tile_matrix[row][col]
                if tile is not None and tile.number == 2048:
                    return True
        return False

    def is_occupied(self, row, col):
        if not self.is_inside(row, col):
            return False
        return self.tile_matrix[row][col] is not None

    def is_inside(self, row, col):
        return 0 <= row < self.grid_height and 0 <= col < self.grid_width
