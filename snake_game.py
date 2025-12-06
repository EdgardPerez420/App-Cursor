"""
Snake Game with High Score System
A simple arcade-style Snake game with SQL Server backend for high scores.
"""

import pygame
import random
import sys
from typing import Optional, List, Dict
from database_manager import DatabaseManager


# Game constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
DARK_GREEN = (0, 200, 0)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)

# Directions
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    """Represents the snake in the game."""
    
    def __init__(self, start_pos: tuple):
        self.body = [start_pos]
        self.direction = RIGHT
        self.grow = False
    
    def move(self):
        """Move the snake one step in the current direction."""
        head_x, head_y = self.body[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        
        self.body.insert(0, new_head)
        
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
    
    def change_direction(self, new_direction: tuple):
        """Change the snake's direction (prevents reversing into itself)."""
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction
    
    def check_collision(self) -> bool:
        """Check if the snake has collided with walls or itself."""
        head_x, head_y = self.body[0]
        
        # Check wall collision
        if head_x < 0 or head_x >= GRID_WIDTH or head_y < 0 or head_y >= GRID_HEIGHT:
            return True
        
        # Check self collision
        if self.body[0] in self.body[1:]:
            return True
        
        return False
    
    def eat_food(self, food_pos: tuple) -> bool:
        """Check if the snake has eaten the food."""
        if self.body[0] == food_pos:
            self.grow = True
            return True
        return False


class Food:
    """Represents the food in the game."""
    
    def __init__(self):
        self.position = self.generate_position()
    
    def generate_position(self) -> tuple:
        """Generate a random food position."""
        x = random.randint(0, GRID_WIDTH - 1)
        y = random.randint(0, GRID_HEIGHT - 1)
        return (x, y)
    
    def respawn(self, snake_body: List[tuple]):
        """Respawn food at a new position (not on snake body)."""
        while True:
            self.position = self.generate_position()
            if self.position not in snake_body:
                break


class Game:
    """Main game class."""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Snake Game - High Score Edition")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.db_manager = db_manager
        self.high_scores: List[Dict] = []
        self.player_name = ""
        self.score = 0
        self.game_over = False
        self.show_high_scores = False
        self.name_input_active = False
        self.name_input_text = ""
        
        # Initialize game objects
        self.reset_game()
        self.load_high_scores()
    
    def reset_game(self):
        """Reset the game to initial state."""
        start_pos = (GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.snake = Snake(start_pos)
        self.food = Food()
        self.food.respawn(self.snake.body)
        self.score = 0
        self.game_over = False
        self.name_input_active = False
        self.name_input_text = ""
    
    def load_high_scores(self):
        """Load top 10 high scores from database."""
        if self.db_manager:
            self.high_scores = self.db_manager.execute_sp_GetTopScores(10)
        else:
            self.high_scores = []
    
    def save_score(self, player_name: str, score: int):
        """Save a new high score to the database."""
        if self.db_manager:
            success = self.db_manager.execute_sp_InsertScore(player_name, score)
            if success:
                # Reload high scores to show the new entry
                self.load_high_scores()
            return success
        return False
    
    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if self.game_over:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_h:
                        self.show_high_scores = not self.show_high_scores
                    elif event.key == pygame.K_ESCAPE:
                        return False
            elif self.name_input_active:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if self.name_input_text.strip():
                            self.player_name = self.name_input_text.strip()
                            self.save_score(self.player_name, self.score)
                            self.name_input_active = False
                            self.game_over = True
                    elif event.key == pygame.K_BACKSPACE:
                        self.name_input_text = self.name_input_text[:-1]
                    else:
                        if event.unicode.isalnum() or event.unicode == ' ':
                            if len(self.name_input_text) < 20:
                                self.name_input_text += event.unicode
            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction(UP)
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction(RIGHT)
                    elif event.key == pygame.K_ESCAPE:
                        return False
                    elif event.key == pygame.K_h:
                        self.show_high_scores = not self.show_high_scores
        
        return True
    
    def update(self):
        """Update game state."""
        if self.game_over or self.name_input_active:
            return
        
        self.snake.move()
        
        if self.snake.eat_food(self.food.position):
            self.score += 10
            self.food.respawn(self.snake.body)
        
        if self.snake.check_collision():
            self.name_input_active = True
    
    def draw_grid(self):
        """Draw the game grid."""
        for x in range(0, WINDOW_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y))
    
    def draw_snake(self):
        """Draw the snake."""
        for i, segment in enumerate(self.snake.body):
            x = segment[0] * GRID_SIZE
            y = segment[1] * GRID_SIZE
            color = DARK_GREEN if i == 0 else GREEN
            pygame.draw.rect(self.screen, color, (x, y, GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(self.screen, BLACK, (x, y, GRID_SIZE, GRID_SIZE), 1)
    
    def draw_food(self):
        """Draw the food."""
        x = self.food.position[0] * GRID_SIZE
        y = self.food.position[1] * GRID_SIZE
        pygame.draw.rect(self.screen, RED, (x, y, GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(self.screen, BLACK, (x, y, GRID_SIZE, GRID_SIZE), 1)
    
    def draw_score(self):
        """Draw the current score."""
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
    
    def draw_game_over(self):
        """Draw game over screen."""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font.render("GAME OVER", True, RED)
        text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 100))
        self.screen.blit(game_over_text, text_rect)
        
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(score_text, score_rect)
        
        if self.name_input_active:
            prompt_text = self.small_font.render("Enter your name:", True, WHITE)
            prompt_rect = prompt_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(prompt_text, prompt_rect)
            
            name_text = self.font.render(self.name_input_text + "_", True, YELLOW)
            name_rect = name_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 40))
            self.screen.blit(name_text, name_rect)
        else:
            instructions = [
                "Press R to Restart",
                "Press H to View High Scores",
                "Press ESC to Quit"
            ]
            y_offset = WINDOW_HEIGHT // 2 + 20
            for instruction in instructions:
                inst_text = self.small_font.render(instruction, True, WHITE)
                inst_rect = inst_text.get_rect(center=(WINDOW_WIDTH // 2, y_offset))
                self.screen.blit(inst_text, inst_rect)
                y_offset += 30
    
    def draw_high_scores(self):
        """Draw high scores overlay."""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        title_text = self.font.render("TOP 10 HIGH SCORES", True, YELLOW)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        if not self.high_scores:
            no_scores_text = self.small_font.render("No high scores yet!", True, WHITE)
            no_scores_rect = no_scores_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(no_scores_text, no_scores_rect)
        else:
            y_offset = 120
            for i, score_data in enumerate(self.high_scores, 1):
                rank = score_data.get('RankPosition', i)
                player = score_data.get('PlayerName', 'Unknown')
                score = score_data.get('Score', 0)
                date_str = score_data.get('FormattedDate', '')
                
                score_line = f"{rank}. {player} - {score} ({date_str})"
                score_text = self.small_font.render(score_line, True, WHITE)
                self.screen.blit(score_text, (WINDOW_WIDTH // 2 - 200, y_offset))
                y_offset += 35
        
        close_text = self.small_font.render("Press H to close", True, GRAY)
        close_rect = close_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50))
        self.screen.blit(close_text, close_rect)
    
    def draw(self):
        """Draw everything on the screen."""
        self.screen.fill(BLACK)
        
        if not self.show_high_scores:
            self.draw_grid()
            self.draw_food()
            self.draw_snake()
            self.draw_score()
        
        if self.game_over:
            self.draw_game_over()
        
        if self.show_high_scores:
            self.draw_high_scores()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop."""
        running = True
        
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(10)  # 10 FPS for snake movement
        
        pygame.quit()
        sys.exit()


def main():
    """Main entry point."""
    # Database configuration
    # Modify these values to match your SQL Server setup
    SERVER = "localhost"  # or "localhost\\SQLEXPRESS" for named instance
    DATABASE = "HighScoreGameDB"  # Create this database in SSMS first
    USE_WINDOWS_AUTH = True  # Set to False to use SQL Authentication
    
    # For SQL Authentication, uncomment and set these:
    # USERNAME = "your_username"
    # PASSWORD = "your_password"
    
    # Initialize database manager
    if USE_WINDOWS_AUTH:
        db_manager = DatabaseManager(
            server=SERVER,
            database=DATABASE,
            use_windows_auth=True
        )
    else:
        db_manager = DatabaseManager(
            server=SERVER,
            database=DATABASE,
            username=USERNAME,
            password=PASSWORD,
            use_windows_auth=False
        )
    
    # Connect to database
    if not db_manager.connect():
        print("Warning: Could not connect to database. Game will run without high score saving.")
        db_manager = None
    
    # Create and run game
    game = Game(db_manager)
    game.run()
    
    # Cleanup
    if db_manager:
        db_manager.disconnect()


if __name__ == "__main__":
    main()

