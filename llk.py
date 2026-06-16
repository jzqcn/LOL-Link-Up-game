import pygame
import sys
import random
import copy
import math
import time

# Constants
CELL_SIZE = 60
MARGIN = 40
GRID_COLS = 8
GRID_ROWS = 8
BOARD_COLS = 10  # including border
BOARD_ROWS = 10
NUM_TYPES = 16
COPIES = 4
WINDOW_WIDTH = GRID_COLS * CELL_SIZE + 2 * MARGIN
WINDOW_HEIGHT = GRID_ROWS * CELL_SIZE + 2 * MARGIN + 60  # extra for info bar

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GRAY = (200, 200, 200)
YELLOW = (255, 255, 0)
GREEN = (0, 200, 0)
LIGHT_BLUE = (173, 216, 230)
BG_COLOR = (240, 240, 240)

class Lianliankan:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('连连看')
        try:
            icon = pygame.image.load('pictures\\logo.png')
            pygame.display.set_icon(icon)
        except:
            pass
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('simhei', 20)
        self.small_font = pygame.font.SysFont('simhei', 16)
        self.load_images()
        self.reset_game()
    
    def load_images(self):
        self.images = {}
        for i in range(1, NUM_TYPES + 1):
            path = f'pictures\\{i}.png'
            try:
                img = pygame.image.load(path)
                img = pygame.transform.scale(img, (CELL_SIZE - 4, CELL_SIZE - 4))
                self.images[i] = img
            except:
                # Create placeholder
                self.images[i] = self.create_placeholder(i)
        
        # Background
        try:
            self.bg_image = pygame.image.load('pictures\\0.png')
        except:
            self.bg_image = None
    
    def create_placeholder(self, num):
        surface = pygame.Surface((CELL_SIZE - 4, CELL_SIZE - 4))
        surface.fill(LIGHT_BLUE)
        # Draw number
        font = pygame.font.SysFont('arial', 24)
        text = font.render(str(num), True, BLACK)
        rect = text.get_rect(center=(CELL_SIZE // 2 - 2, CELL_SIZE // 2 - 2))
        surface.blit(text, rect)
        return surface
    
    def reset_game(self):
        # Initialize board (10x10, border cells are always 0)
        self.board = [[0] * BOARD_COLS for _ in range(BOARD_ROWS)]
        
        # Place tiles
        tiles = []
        for i in range(1, NUM_TYPES + 1):
            tiles.extend([i] * COPIES)
        random.shuffle(tiles)
        
        idx = 0
        for r in range(1, GRID_ROWS + 1):
            for c in range(1, GRID_COLS + 1):
                self.board[r][c] = tiles[idx]
                idx += 1
        
        self.selected = []  # list of (row, col) selected
        self.picture_left = NUM_TYPES * COPIES
        self.playtime = 120
        self.last_tick = time.time()
        self.wash_count = 3
        self.game_over = False
        self.game_result = ''  # 'win' or 'lose'
        self.link_path = []  # path for drawing connection line
        self.link_timer = 0
        self.message = ''
        self.message_timer = 0
        self.sound_on = True
    
    def get_cell_pos(self, row, col):
        """Get screen position for a cell"""
        x = MARGIN + (col - 1) * CELL_SIZE
        y = MARGIN + (row - 1) * CELL_SIZE
        return x, y
    
    def get_cell_center(self, row, col):
        x, y = self.get_cell_pos(row, col)
        return x + CELL_SIZE // 2, y + CELL_SIZE // 2
    
    def pos_to_cell(self, mx, my):
        """Convert mouse position to grid cell (row, col) or None"""
        col = (mx - MARGIN) // CELL_SIZE + 1
        row = (my - MARGIN) // CELL_SIZE + 1
        if 1 <= row <= GRID_ROWS and 1 <= col <= GRID_COLS:
            return row, col
        return None
    
    def can_connect_straight(self, r1, c1, r2, c2):
        """Check if two points can be connected by a straight line (same row or col)"""
        if r1 == r2:
            for c in range(min(c1, c2) + 1, max(c1, c2)):
                if self.board[r1][c] != 0:
                    return False
            return True
        elif c1 == c2:
            for r in range(min(r1, r2) + 1, max(r1, r2)):
                if self.board[r][c1] != 0:
                    return False
            return True
        return False
    
    def can_connect(self, r1, c1, r2, c2):
        """Check if two tiles can be connected with at most 2 turns.
        Returns the path as list of points, or None."""
        if (r1, c1) == (r2, c2):
            return None
        
        # Direct line (0 turns)
        if r1 == r2 or c1 == c2:
            if self.can_connect_straight(r1, c1, r2, c2):
                return [(r1, c1), (r2, c2)]
        
        # One turn (L-shape) - two possible corner points
        # Corner at (r1, c2)
        if self.board[r1][c2] == 0:
            if self.can_connect_straight(r1, c1, r1, c2) and \
               self.can_connect_straight(r1, c2, r2, c2):
                return [(r1, c1), (r1, c2), (r2, c2)]
        # Corner at (r2, c1)
        if self.board[r2][c1] == 0:
            if self.can_connect_straight(r2, c1, r2, c2) and \
               self.can_connect_straight(r1, c1, r2, c1):
                return [(r1, c1), (r2, c1), (r2, c2)]
        
        # Two turns - scan all possible intermediate rows
        for r in range(0, BOARD_ROWS):
            if r == r1 or r == r2:
                continue
            if self.board[r][c1] == 0 and self.board[r][c2] == 0:
                if self.can_connect_straight(r1, c1, r, c1) and \
                   self.can_connect_straight(r, c1, r, c2) and \
                   self.can_connect_straight(r, c2, r2, c2):
                    return [(r1, c1), (r, c1), (r, c2), (r2, c2)]
        
        # Two turns - scan all possible intermediate columns
        for c in range(0, BOARD_COLS):
            if c == c1 or c == c2:
                continue
            if self.board[r1][c] == 0 and self.board[r2][c] == 0:
                if self.can_connect_straight(r1, c1, r1, c) and \
                   self.can_connect_straight(r1, c, r2, c) and \
                   self.can_connect_straight(r2, c, r2, c2):
                    return [(r1, c1), (r1, c), (r2, c), (r2, c2)]
        
        return None
    
    def shuffle_board(self):
        """Shuffle remaining tiles"""
        tiles = []
        positions = []
        for r in range(1, GRID_ROWS + 1):
            for c in range(1, GRID_COLS + 1):
                if self.board[r][c] != 0:
                    tiles.append(self.board[r][c])
                    positions.append((r, c))
        
        random.shuffle(tiles)
        for i, (r, c) in enumerate(positions):
            self.board[r][c] = tiles[i]
        
        self.selected = []
    
    def has_valid_moves(self):
        """Check if there are any valid moves left"""
        tiles = []
        for r in range(1, GRID_ROWS + 1):
            for c in range(1, GRID_COLS + 1):
                if self.board[r][c] != 0:
                    tiles.append((r, c))
        
        for i in range(len(tiles)):
            for j in range(i + 1, len(tiles)):
                r1, c1 = tiles[i]
                r2, c2 = tiles[j]
                if self.board[r1][c1] == self.board[r2][c2]:
                    if self.can_connect(r1, c1, r2, c2):
                        return True
        return False
    
    def draw_board(self):
        # Background
        if self.bg_image:
            bg_rect = self.bg_image.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(self.bg_image, bg_rect)
        else:
            self.screen.fill(BG_COLOR)
        
        # Draw grid lines (subtle)
        for r in range(GRID_ROWS + 1):
            y = MARGIN + r * CELL_SIZE
            pygame.draw.line(self.screen, GRAY, (MARGIN, y), (MARGIN + GRID_COLS * CELL_SIZE, y))
        for c in range(GRID_COLS + 1):
            x = MARGIN + c * CELL_SIZE
            pygame.draw.line(self.screen, GRAY, (x, MARGIN), (x, MARGIN + GRID_ROWS * CELL_SIZE))
        
        # Draw tiles
        for r in range(1, GRID_ROWS + 1):
            for c in range(1, GRID_COLS + 1):
                if self.board[r][c] != 0:
                    x, y = self.get_cell_pos(r, c)
                    # Tile background
                    rect = pygame.Rect(x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4)
                    pygame.draw.rect(self.screen, WHITE, rect)
                    pygame.draw.rect(self.screen, BLACK, rect, 1)
                    # Image
                    img = self.images.get(self.board[r][c])
                    if img:
                        self.screen.blit(img, (x + 2, y + 2))
        
        # Draw selection highlight
        for (r, c) in self.selected:
            x, y = self.get_cell_pos(r, c)
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.screen, RED, rect, 3)
        
        # Draw connection line
        if self.link_path and self.link_timer > 0:
            points = [self.get_cell_center(r, c) for r, c in self.link_path]
            if len(points) >= 2:
                pygame.draw.lines(self.screen, RED, False, points, 3)
        
        # Info bar
        info_y = MARGIN + GRID_ROWS * CELL_SIZE + 10
        
        # Timer
        timer_text = self.font.render(f'时间: {self.playtime}s', True, WHITE)
        self.screen.blit(timer_text, (MARGIN, info_y))
        
        # Remaining tiles
        remain_text = self.font.render(f'剩余: {self.picture_left}', True, WHITE)
        self.screen.blit(remain_text, (MARGIN + 150, info_y))
        
        # Shuffle button
        shuffle_rect = pygame.Rect(MARGIN + 280, info_y, 120, 30)
        pygame.draw.rect(self.screen, LIGHT_BLUE, shuffle_rect)
        pygame.draw.rect(self.screen, BLACK, shuffle_rect, 1)
        shuffle_text = self.small_font.render(f'洗牌({self.wash_count})', True, BLACK)
        self.screen.blit(shuffle_text, (shuffle_rect.x + 20, shuffle_text.get_rect(center=shuffle_rect.center).y))
        self.shuffle_rect = shuffle_rect
        
        # Sound toggle
        sound_rect = pygame.Rect(MARGIN + 420, info_y, 100, 30)
        pygame.draw.rect(self.screen, LIGHT_BLUE, sound_rect)
        pygame.draw.rect(self.screen, BLACK, sound_rect, 1)
        sound_text = self.small_font.render('声音:开' if self.sound_on else '声音:关', True, BLACK)
        self.screen.blit(sound_text, (sound_rect.x + 15, sound_text.get_rect(center=sound_rect.center).y))
        self.sound_rect = sound_rect
        
        # Message
        if self.message and self.message_timer > 0:
            msg_text = self.font.render(self.message, True, GREEN)
            msg_rect = msg_text.get_rect(center=(WINDOW_WIDTH // 2, MARGIN - 15))
            self.screen.blit(msg_text, msg_rect)
        
        # Game over overlay
        if self.game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            if self.game_result == 'win':
                result_text = self.font.render('恭喜胜利！点击任意处重新开始', True, YELLOW)
            else:
                result_text = self.font.render('时间到！点击任意处重新开始', True, RED)
            rect = result_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(result_text, rect)
    
    def handle_click(self, mx, my):
        if self.game_over:
            self.reset_game()
            return
        
        # Check shuffle button
        if hasattr(self, 'shuffle_rect') and self.shuffle_rect.collidepoint(mx, my):
            if self.wash_count > 0:
                self.wash_count -= 1
                self.shuffle_board()
                self.message = '已洗牌!'
                self.message_timer = 30
            return
        
        # Check sound toggle
        if hasattr(self, 'sound_rect') and self.sound_rect.collidepoint(mx, my):
            self.sound_on = not self.sound_on
            return
        
        cell = self.pos_to_cell(mx, my)
        if cell is None:
            return
        
        row, col = cell
        if self.board[row][col] == 0:
            return
        
        if (row, col) in self.selected:
            self.selected.remove((row, col))
            return
        
        self.selected.append((row, col))
        
        if len(self.selected) == 2:
            (r1, c1), (r2, c2) = self.selected
            
            if self.board[r1][c1] == self.board[r2][c2]:
                path = self.can_connect(r1, c1, r2, c2)
                if path:
                    # Match found!
                    self.link_path = path
                    self.link_timer = 15
                    self.board[r1][c1] = 0
                    self.board[r2][c2] = 0
                    self.picture_left -= 2
                    self.playtime += 2
                    self.message = '+2s'
                    self.message_timer = 30
                    self.selected = []
                    
                    if self.picture_left == 0:
                        self.game_over = True
                        self.game_result = 'win'
                    elif not self.has_valid_moves():
                        if self.wash_count > 0:
                            self.wash_count -= 1
                            self.shuffle_board()
                            self.message = '无可消除项，自动洗牌!'
                            self.message_timer = 60
                        else:
                            self.game_over = True
                            self.game_result = 'lose'
                    return
            
            # No match
            self.selected = []
    
    def update(self):
        if not self.game_over:
            now = time.time()
            if now - self.last_tick >= 1.0:
                self.playtime -= 1
                self.last_tick = now
                if self.playtime <= 0:
                    self.game_over = True
                    self.game_result = 'lose'
        
        if self.link_timer > 0:
            self.link_timer -= 1
            if self.link_timer == 0:
                self.link_path = []
        
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer == 0:
                self.message = ''
    
    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_click(*event.pos)
            
            self.update()
            self.draw_board()
            pygame.display.flip()
            self.clock.tick(30)

if __name__ == '__main__':
    game = Lianliankan()
    game.run()