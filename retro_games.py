import pygame
import random
import sys
from enum import Enum
from collections import deque

pygame.init()
pygame.joystick.init()  # Initialiser les manettes

# ===== CONSTANTES =====
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GRID_SIZE = 20

# Couleurs
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
GRAY = (128, 128, 128)

# ===== CLASSE POUR GÉRER LES ÉTATS =====
class GameState(Enum):
    MENU = 1
    SNAKE = 2
    PONG = 3
    TETRIS = 4
    GAME_OVER = 5

# ===== CLASSE POUR GÉRER LES INPUTS MANETTE =====
class JoystickManager:
    def __init__(self):
        self.joystick = None
        self.init_joystick()
        self.deadzone = 0.5  # Deadzone pour les sticks analogiques
    
    def init_joystick(self):
        joystick_count = pygame.joystick.get_count()
        if joystick_count > 0:
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()
            print(f"✓ Manette connectée: {self.joystick.get_name()}")
        else:
            print("⚠️ Aucune manette détectée - Utilise le clavier")
    
    def get_direction(self):
        """Retourne la direction du D-Pad ou Left Stick"""
        if not self.joystick:
            return None
        
        # D-Pad (hat)
        hat = self.joystick.get_hat(0)
        if hat[0] != 0 or hat[1] != 0:  # Si D-Pad activé
            return hat  # Retourne (x, y) avec valeurs -1, 0, 1
        
        # Left Stick (axes 0 et 1)
        try:
            x_axis = self.joystick.get_axis(0)
            y_axis = self.joystick.get_axis(1)
            
            # Appliquer deadzone
            if abs(x_axis) > self.deadzone or abs(y_axis) > self.deadzone:
                x = 1 if x_axis > self.deadzone else (-1 if x_axis < -self.deadzone else 0)
                y = 1 if y_axis > self.deadzone else (-1 if y_axis < -self.deadzone else 0)
                return (x, -y)  # Inverse Y pour que haut = négatif
        except:
            pass
        
        return None
    
    def get_vertical(self):
        """Retourne seulement la direction verticale pour Pong"""
        direction = self.get_direction()
        if direction:
            return direction[1]  # Retourne seulement Y
        return 0
    
    def get_horizontal(self):
        """Retourne seulement la direction horizontale"""
        direction = self.get_direction()
        if direction:
            return direction[0]  # Retourne seulement X
        return 0
    
    def is_button_pressed(self, button):
        """Vérifie si un bouton est appuyé"""
        if not self.joystick:
            return False
        try:
            return self.joystick.get_button(button)
        except:
            return False
    
    def is_y_button(self):
        """Bouton Y (rotation pour Tetris)"""
        return self.is_button_pressed(3)
    
    def is_a_button(self):
        """Bouton A"""
        return self.is_button_pressed(0)
    
    def is_menu_button(self):
        """Back/Menu button"""
        return self.is_button_pressed(6)  # Back button

# ===== SNAKE GAME =====
class SnakeGame:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.snake = deque([(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)])
        self.direction = (GRID_SIZE, 0)
        self.next_direction = (GRID_SIZE, 0)
        self.food = self.spawn_food()
        self.score = 0
        self.game_over = False
        
    def spawn_food(self):
        while True:
            x = random.randint(0, (SCREEN_WIDTH - GRID_SIZE) // GRID_SIZE) * GRID_SIZE
            y = random.randint(0, (SCREEN_HEIGHT - GRID_SIZE) // GRID_SIZE) * GRID_SIZE
            if (x, y) not in self.snake:
                return (x, y)
    
    def update(self):
        if self.game_over:
            return
            
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        
        # Collision avec les murs
        if (new_head[0] < 0 or new_head[0] >= SCREEN_WIDTH or
            new_head[1] < 0 or new_head[1] >= SCREEN_HEIGHT):
            self.game_over = True
            return
        
        # Collision avec soi-même
        if new_head in self.snake:
            self.game_over = True
            return
        
        self.snake.appendleft(new_head)
        
        # Manger la nourriture
        if new_head == self.food:
            self.score += 10
            self.food = self.spawn_food()
        else:
            self.snake.pop()
    
    def handle_joystick(self, joystick_manager):
        """Gérer les inputs manette Xbox"""
        direction = joystick_manager.get_direction()
        if direction:
            x, y = direction
            if x == 1:  # Droite
                self.next_direction = (GRID_SIZE, 0)
            elif x == -1:  # Gauche
                self.next_direction = (-GRID_SIZE, 0)
            elif y == 1:  # Haut
                self.next_direction = (0, -GRID_SIZE)
            elif y == -1:  # Bas
                self.next_direction = (0, GRID_SIZE)
    
    def draw(self, screen):
        screen.fill(BLACK)
        
        # Serpent
        for segment in self.snake:
            pygame.draw.rect(screen, GREEN, (segment[0], segment[1], GRID_SIZE - 2, GRID_SIZE - 2))
        
        # Nourriture
        pygame.draw.rect(screen, RED, (self.food[0], self.food[1], GRID_SIZE - 2, GRID_SIZE - 2))
        
        # Score
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        if self.game_over:
            game_over_font = pygame.font.Font(None, 72)
            game_over_text = game_over_font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 36))
            small_font = pygame.font.Font(None, 30)
            restart_text = small_font.render("Press SPACE to restart or ESC for menu", True, WHITE)
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 + 50))

# ===== PONG GAME =====
class PongGame:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.paddle_height = 80
        self.paddle_width = 15
        self.ball_size = 10
        
        self.left_paddle_y = SCREEN_HEIGHT // 2 - self.paddle_height // 2
        self.right_paddle_y = SCREEN_HEIGHT // 2 - self.paddle_height // 2
        
        self.ball_x = SCREEN_WIDTH // 2
        self.ball_y = SCREEN_HEIGHT // 2
        self.ball_vx = 5
        self.ball_vy = 5
        
        self.left_score = 0
        self.right_score = 0
        self.game_over = False
    
    def update(self):
        if self.game_over:
            return
        
        # Mouvements des paddles (IA simple pour joueur 2)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] and self.left_paddle_y > 0:
            self.left_paddle_y -= 6
        if keys[pygame.K_s] and self.left_paddle_y < SCREEN_HEIGHT - self.paddle_height:
            self.left_paddle_y += 6
        
        # IA pour joueur 2
        paddle_center = self.right_paddle_y + self.paddle_height // 2
        if paddle_center < self.ball_y - 35:
            self.right_paddle_y += 5
        elif paddle_center > self.ball_y + 35:
            self.right_paddle_y -= 5
        
        self.right_paddle_y = max(0, min(SCREEN_HEIGHT - self.paddle_height, self.right_paddle_y))
        
        # Mouvement de la balle
        self.ball_x += self.ball_vx
        self.ball_y += self.ball_vy
        
        # Collision avec haut/bas
        if self.ball_y < 0 or self.ball_y > SCREEN_HEIGHT - self.ball_size:
            self.ball_vy = -self.ball_vy
        
        # Collision avec paddles
        if (self.ball_x < 50 and 
            self.left_paddle_y < self.ball_y < self.left_paddle_y + self.paddle_height):
            self.ball_vx = -self.ball_vx
            self.ball_x = 50
        
        if (self.ball_x > SCREEN_WIDTH - 50 and 
            self.right_paddle_y < self.ball_y < self.right_paddle_y + self.paddle_height):
            self.ball_vx = -self.ball_vx
            self.ball_x = SCREEN_WIDTH - 50
        
        # Scores
        if self.ball_x < 0:
            self.right_score += 1
            self.reset_ball()
        if self.ball_x > SCREEN_WIDTH:
            self.left_score += 1
            self.reset_ball()
        
        if self.left_score >= 10 or self.right_score >= 10:
            self.game_over = True
    
    def handle_joystick(self, joystick_manager):
        """Gérer les inputs manette Xbox pour Pong"""
        vertical = joystick_manager.get_vertical()
        if vertical == 1:  # Bas
            if self.left_paddle_y < SCREEN_HEIGHT - self.paddle_height:
                self.left_paddle_y += 6
        elif vertical == -1:  # Haut
            if self.left_paddle_y > 0:
                self.left_paddle_y -= 6
    
    def reset_ball(self):
        self.ball_x = SCREEN_WIDTH // 2
        self.ball_y = SCREEN_HEIGHT // 2
        self.ball_vx = random.choice([-5, 5])
        self.ball_vy = random.choice([-5, 5])
    
    def draw(self, screen):
        screen.fill(BLACK)
        
        # Ligne du milieu
        for y in range(0, SCREEN_HEIGHT, 20):
            pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH // 2 - 2, y, 4, 10))
        
        # Paddles
        pygame.draw.rect(screen, BLUE, (20, self.left_paddle_y, self.paddle_width, self.paddle_height))
        pygame.draw.rect(screen, RED, (SCREEN_WIDTH - 35, self.right_paddle_y, self.paddle_width, self.paddle_height))
        
        # Balle
        pygame.draw.rect(screen, WHITE, (self.ball_x, self.ball_y, self.ball_size, self.ball_size))
        
        # Scores
        font = pygame.font.Font(None, 72)
        left_text = font.render(str(self.left_score), True, BLUE)
        right_text = font.render(str(self.right_score), True, RED)
        screen.blit(left_text, (SCREEN_WIDTH // 4, 50))
        screen.blit(right_text, (3 * SCREEN_WIDTH // 4 - 50, 50))
        
        if self.game_over:
            game_over_font = pygame.font.Font(None, 72)
            winner = "LEFT WINS!" if self.left_score >= 10 else "RIGHT WINS!"
            winner_text = game_over_font.render(winner, True, YELLOW)
            screen.blit(winner_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 - 36))
            small_font = pygame.font.Font(None, 30)
            restart_text = small_font.render("Press SPACE to restart or ESC for menu", True, WHITE)
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 + 50))

# ===== TETRIS GAME =====
class TetrisGame:
    TETROMINOS = [
        [(0, 0), (1, 0), (2, 0), (3, 0)],  # I
        [(0, 0), (1, 0), (0, 1), (1, 1)],  # O
        [(0, 0), (1, 0), (2, 0), (2, 1)],  # L
        [(0, 0), (1, 0), (2, 0), (0, 1)],  # J
        [(1, 0), (2, 0), (0, 1), (1, 1)],  # S
        [(0, 0), (1, 0), (1, 1), (2, 1)],  # Z
        [(0, 0), (1, 0), (2, 0), (1, 1)],  # T
    ]
    
    COLORS = [CYAN, YELLOW, MAGENTA, BLUE, GREEN, RED, WHITE]
    
    def __init__(self):
        self.grid_width = 10
        self.grid_height = 20
        self.cell_size = 25
        self.grid = [[0 for _ in range(self.grid_width)] for _ in range(self.grid_height)]
        self.current_tetromino = self.spawn_tetromino()
        self.current_x = self.grid_width // 2
        self.current_y = 0
        self.current_rotation = 0
        self.score = 0
        self.game_over = False
        self.fall_speed = 0
        
    def spawn_tetromino(self):
        tetromino = random.choice(self.TETROMINOS)
        self.current_color_idx = self.TETROMINOS.index(tetromino)
        return [list(block) for block in tetromino]
    
    def rotate(self):
        rotated = [[-y, x] for x, y in self.current_tetromino]
        return rotated
    
    def can_place(self, x, y, tetromino):
        for block_x, block_y in tetromino:
            final_x = x + block_x
            final_y = y + block_y
            if final_x < 0 or final_x >= self.grid_width or final_y >= self.grid_height:
                return False
            if final_y >= 0 and self.grid[final_y][final_x] != 0:
                return False
        return True
    
    def place_tetromino(self):
        for block_x, block_y in self.current_tetromino:
            final_x = self.current_x + block_x
            final_y = self.current_y + block_y
            if final_y >= 0:
                self.grid[final_y][final_x] = self.current_color_idx + 1
        
        self.clear_lines()
        self.current_tetromino = self.spawn_tetromino()
        self.current_x = self.grid_width // 2
        self.current_y = 0
        
        if not self.can_place(self.current_x, self.current_y, self.current_tetromino):
            self.game_over = True
    
    def clear_lines(self):
        lines_to_clear = []
        for y in range(self.grid_height):
            if all(self.grid[y][x] != 0 for x in range(self.grid_width)):
                lines_to_clear.append(y)
        
        for y in lines_to_clear:
            del self.grid[y]
            self.grid.insert(0, [0 for _ in range(self.grid_width)])
            self.score += 100
    
    def update(self):
        if self.game_over:
            return
        
        self.fall_speed += 1
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.can_place(self.current_x - 1, self.current_y, self.current_tetromino):
            self.current_x -= 1
        if keys[pygame.K_RIGHT] and self.can_place(self.current_x + 1, self.current_y, self.current_tetromino):
            self.current_x += 1
        if keys[pygame.K_UP]:
            rotated = self.rotate()
            if self.can_place(self.current_x, self.current_y, rotated):
                self.current_tetromino = rotated
        if keys[pygame.K_DOWN]:
            if self.can_place(self.current_x, self.current_y + 1, self.current_tetromino):
                self.current_y += 1
        
        if self.fall_speed >= 30:
            if self.can_place(self.current_x, self.current_y + 1, self.current_tetromino):
                self.current_y += 1
            else:
                self.place_tetromino()
            self.fall_speed = 0
    
    def handle_joystick(self, joystick_manager):
        """Gérer les inputs manette Xbox pour Tetris"""
        horizontal = joystick_manager.get_horizontal()
        vertical = joystick_manager.get_vertical()
        
        if horizontal == -1:  # Gauche
            if self.can_place(self.current_x - 1, self.current_y, self.current_tetromino):
                self.current_x -= 1
        elif horizontal == 1:  # Droite
            if self.can_place(self.current_x + 1, self.current_y, self.current_tetromino):
                self.current_x += 1
        
        if vertical == 1:  # Bas - accélérer la chute
            if self.can_place(self.current_x, self.current_y + 1, self.current_tetromino):
                self.current_y += 1
        
        if joystick_manager.is_y_button():  # Bouton Y pour rotationner
            rotated = self.rotate()
            if self.can_place(self.current_x, self.current_y, rotated):
                self.current_tetromino = rotated
    
    def draw(self, screen):
        screen.fill(BLACK)
        
        # Grille
        offset_x = 50
        offset_y = 50
        
        for y in range(self.grid_height):
            for x in range(self.grid_width):
                rect = pygame.Rect(
                    offset_x + x * self.cell_size,
                    offset_y + y * self.cell_size,
                    self.cell_size - 1,
                    self.cell_size - 1
                )
                if self.grid[y][x] != 0:
                    pygame.draw.rect(screen, self.COLORS[self.grid[y][x] - 1], rect)
                pygame.draw.rect(screen, GRAY, rect, 1)
        
        # Tetromino courant
        for block_x, block_y in self.current_tetromino:
            final_x = self.current_x + block_x
            final_y = self.current_y + block_y
            if final_y >= 0:
                rect = pygame.Rect(
                    offset_x + final_x * self.cell_size,
                    offset_y + final_y * self.cell_size,
                    self.cell_size - 1,
                    self.cell_size - 1
                )
                pygame.draw.rect(screen, self.COLORS[self.current_color_idx], rect)
        
        # Score
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (offset_x + self.grid_width * self.cell_size + 50, 50))
        
        if self.game_over:
            game_over_font = pygame.font.Font(None, 72)
            game_over_text = game_over_font.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 36))
            small_font = pygame.font.Font(None, 30)
            restart_text = small_font.render("Press SPACE to restart or ESC for menu", True, WHITE)
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 + 50))

# ===== MENU PRINCIPAL =====
def draw_menu(screen, joystick_manager=None):
    screen.fill(BLACK)
    
    title_font = pygame.font.Font(None, 72)
    title = title_font.render("RETRO GAMES", True, CYAN)
    screen.blit(title, (SCREEN_WIDTH // 2 - 250, 100))
    
    menu_font = pygame.font.Font(None, 48)
    options = [
        "1 - SNAKE",
        "2 - PONG",
        "3 - TETRIS",
        "ESC - QUIT"
    ]
    
    y = 250
    for option in options:
        text = menu_font.render(option, True, WHITE)
        screen.blit(text, (SCREEN_WIDTH // 2 - 150, y))
        y += 80
    
    small_font = pygame.font.Font(None, 24)
    controls = small_font.render("CLAVIER: Arrow Keys | MANETTE: D-Pad ou Left Stick", True, GRAY)
    screen.blit(controls, (50, SCREEN_HEIGHT - 80))
    
    # Afficher l'état de la manette
    if joystick_manager and joystick_manager.joystick:
        controller_text = small_font.render("✓ Manette connectée", True, GREEN)
    else:
        controller_text = small_font.render("⚠️ Manette non détectée", True, YELLOW)
    screen.blit(controller_text, (50, SCREEN_HEIGHT - 50))

# ===== MAIN LOOP =====
def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Retro Games Collection - Manette Xbox Supportée!")
    clock = pygame.time.Clock()
    
    # Initialiser la manette
    joystick_manager = JoystickManager()
    
    state = GameState.MENU
    snake_game = None
    pong_game = None
    tetris_game = None
    
    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Événements clavier
            if event.type == pygame.KEYDOWN:
                if state == GameState.MENU:
                    if event.key == pygame.K_1:
                        state = GameState.SNAKE
                        snake_game = SnakeGame()
                    elif event.key == pygame.K_2:
                        state = GameState.PONG
                        pong_game = PongGame()
                    elif event.key == pygame.K_3:
                        state = GameState.TETRIS
                        tetris_game = TetrisGame()
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                
                elif event.key == pygame.K_ESCAPE:
                    state = GameState.MENU
                
                elif event.key == pygame.K_SPACE:
                    if state == GameState.SNAKE and snake_game.game_over:
                        snake_game = SnakeGame()
                    elif state == GameState.PONG and pong_game.game_over:
                        pong_game = PongGame()
                    elif state == GameState.TETRIS and tetris_game.game_over:
                        tetris_game = TetrisGame()
                
                # Contrôles clavier spécifiques
                if state == GameState.SNAKE:
                    if event.key == pygame.K_LEFT:
                        snake_game.next_direction = (-GRID_SIZE, 0)
                    elif event.key == pygame.K_RIGHT:
                        snake_game.next_direction = (GRID_SIZE, 0)
                    elif event.key == pygame.K_UP:
                        snake_game.next_direction = (0, -GRID_SIZE)
                    elif event.key == pygame.K_DOWN:
                        snake_game.next_direction = (0, GRID_SIZE)
            
            # Événements manette
            if event.type == pygame.JOYBUTTONDOWN:
                # Bouton Start (9) pour aller au menu
                if joystick_manager.is_menu_button():
                    state = GameState.MENU
                # Bouton A pour redémarrer après game over
                if joystick_manager.is_a_button():
                    if state == GameState.SNAKE and snake_game and snake_game.game_over:
                        snake_game = SnakeGame()
                    elif state == GameState.PONG and pong_game and pong_game.game_over:
                        pong_game = PongGame()
                    elif state == GameState.TETRIS and tetris_game and tetris_game.game_over:
                        tetris_game = TetrisGame()
        
        # Update
        if state == GameState.MENU:
            pass
        elif state == GameState.SNAKE:
            snake_game.update()
            snake_game.handle_joystick(joystick_manager)
        elif state == GameState.PONG:
            pong_game.update()
            pong_game.handle_joystick(joystick_manager)
        elif state == GameState.TETRIS:
            tetris_game.update()
            tetris_game.handle_joystick(joystick_manager)
        
        # Draw
        if state == GameState.MENU:
            draw_menu(screen, joystick_manager)
        elif state == GameState.SNAKE:
            snake_game.draw(screen)
        elif state == GameState.PONG:
            pong_game.draw(screen)
        elif state == GameState.TETRIS:
            tetris_game.draw(screen)
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
