import pygame
import random
import sys
import math

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
GROUND_HEIGHT = 100
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 100, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
PURPLE = (128, 0, 128)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 60
        self.vel_y = 0
        self.jumping = False
        self.ducking = False
        self.sliding = False
        self.slide_timer = 0
        self.slide_speed = 0
        self.ground_y = SCREEN_HEIGHT - GROUND_HEIGHT - self.height
        self.duck_height = 30
        self.slide_height = 25
        self.animation_frame = 0
        self.run_cycle = 0
        self.bob_offset = 0
        self.expression = "happy"  # happy, excited, focused, sad
        
    def update(self):
        keys = pygame.key.get_pressed()
        
        # Jump
        if keys[pygame.K_SPACE] and not self.jumping and not self.ducking and not self.sliding:
            self.vel_y = -15
            self.jumping = True
            
        # Duck (hold down)
        if keys[pygame.K_DOWN]:
            if not self.jumping and not self.sliding:
                self.ducking = True
                self.height = self.duck_height
        else:
            self.ducking = False
            if not self.sliding:
                self.height = 60
        
        # Slide (press S key or double-tap down)
        if keys[pygame.K_s] and not self.jumping and not self.sliding and not self.ducking:
            self.sliding = True
            self.slide_timer = 60  # Slide for 1 second at 60 FPS
            self.slide_speed = 8   # Extra forward speed while sliding
            self.height = self.slide_height
            
        # Update sliding
        if self.sliding:
            self.slide_timer -= 1
            self.slide_speed *= 0.95  # Gradually slow down slide
            
            if self.slide_timer <= 0:
                self.sliding = False
                self.slide_speed = 0
                self.height = 60
            
        # Apply gravity
        if self.jumping:
            self.vel_y += 0.8
            self.y += self.vel_y
            
            # Land on ground
            if self.y >= self.ground_y:
                self.y = self.ground_y
                self.jumping = False
                self.vel_y = 0
                # Brief excited expression when landing
                self.expression = "excited"
        
        # Animation updates
        self.animation_frame += 1
        self.run_cycle += 0.3
        
        # Update facial expression based on state
        if self.jumping:
            self.expression = "excited"
        elif self.sliding:
            self.expression = "focused"
        else:
            self.expression = "happy"
        
        # Running bob effect
        if not self.jumping and not self.sliding:
            self.bob_offset = int(math.sin(self.run_cycle) * 2)
    
    def draw_human_character(self, screen):
        # Calculate positions
        base_x = self.x
        base_y = self.y + self.bob_offset
        
        if self.ducking:
            base_y = self.y + 20  # Lower position when ducking
        elif self.sliding:
            base_y = self.y + 25  # Even lower when sliding
        
        # Body colors
        skin_color = (255, 220, 177)  # Light skin tone
        if self.sliding:
            shirt_color = PURPLE  # Purple when sliding
        elif self.ducking:
            shirt_color = GREEN   # Green when ducking
        else:
            shirt_color = BLUE    # Blue when running/jumping
        pants_color = (50, 50, 150)
        shoe_color = BLACK
        
        if self.sliding:
            # Sliding pose - character is horizontal and moving fast
            # Head (rotated)
            pygame.draw.circle(screen, skin_color, (base_x + 10, base_y + 8), 8)
            
            # Hair
            pygame.draw.arc(screen, (101, 67, 33), (base_x + 2, base_y, 16, 14), 0, math.pi, 2)
            
            # Body (horizontal, stretched)
            pygame.draw.ellipse(screen, shirt_color, (base_x + 5, base_y + 12, 30, 10))
            
            # Arms (stretched forward)
            pygame.draw.line(screen, skin_color, (base_x + 35, base_y + 15), (base_x + 45, base_y + 12), 3)
            pygame.draw.line(screen, skin_color, (base_x + 35, base_y + 18), (base_x + 45, base_y + 21), 3)
            
            # Legs (stretched backward)
            pygame.draw.line(screen, pants_color, (base_x - 5, base_y + 15), (base_x + 8, base_y + 17), 4)
            pygame.draw.line(screen, pants_color, (base_x - 5, base_y + 18), (base_x + 8, base_y + 20), 4)
            
            # Slide dust effect
            dust_offset = int(self.animation_frame * 0.5) % 10
            for i in range(5):
                dust_x = base_x - 10 - i * 8 + dust_offset
                dust_y = base_y + 20 + random.randint(-2, 2)
                if dust_x > -20:  # Only draw if on screen
                    pygame.draw.circle(screen, GRAY, (dust_x, dust_y), 2)
            
        elif not self.ducking:
            # Normal standing/running pose
            # Head
            pygame.draw.circle(screen, skin_color, (base_x + 20, base_y + 12), 12)
            
            # Hair
            pygame.draw.arc(screen, (101, 67, 33), (base_x + 8, base_y, 24, 20), 0, math.pi, 3)
            
            # Body (torso)
            pygame.draw.rect(screen, shirt_color, (base_x + 12, base_y + 24, 16, 20))
            
            # Arms with running motion
            arm_swing = int(math.sin(self.run_cycle) * 8)
            # Left arm
            pygame.draw.line(screen, skin_color, 
                           (base_x + 12, base_y + 28), 
                           (base_x + 8, base_y + 32 + arm_swing), 4)
            # Right arm  
            pygame.draw.line(screen, skin_color, 
                           (base_x + 28, base_y + 28), 
                           (base_x + 32, base_y + 32 - arm_swing), 4)
            
            # Legs with running motion
            leg_swing = int(math.sin(self.run_cycle) * 6)
            # Left leg (thigh)
            pygame.draw.line(screen, pants_color, 
                           (base_x + 16, base_y + 44), 
                           (base_x + 14 + leg_swing, base_y + 55), 5)
            # Left leg (shin)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 14 + leg_swing, base_y + 55), 
                           (base_x + 12 + leg_swing, base_y + 65), 3)
            
            # Right leg (thigh)
            pygame.draw.line(screen, pants_color, 
                           (base_x + 24, base_y + 44), 
                           (base_x + 26 - leg_swing, base_y + 55), 5)
            # Right leg (shin)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 26 - leg_swing, base_y + 55), 
                           (base_x + 28 - leg_swing, base_y + 65), 3)
            
            # Feet
            pygame.draw.ellipse(screen, shoe_color, 
                              (base_x + 8 + leg_swing, base_y + 63, 12, 6))
            pygame.draw.ellipse(screen, shoe_color, 
                              (base_x + 24 - leg_swing, base_y + 63, 12, 6))
        else:
            # Ducking/sliding pose
            # Head (lower)
            pygame.draw.circle(screen, skin_color, (base_x + 15, base_y + 8), 10)
            
            # Hair
            pygame.draw.arc(screen, (101, 67, 33), (base_x + 5, base_y - 2, 20, 16), 0, math.pi, 3)
            
            # Body (horizontal)
            pygame.draw.ellipse(screen, shirt_color, (base_x + 8, base_y + 15, 25, 12))
            
            # Arms (supporting slide)
            pygame.draw.line(screen, skin_color, (base_x + 8, base_y + 18), (base_x + 2, base_y + 25), 4)
            pygame.draw.line(screen, skin_color, (base_x + 32, base_y + 18), (base_x + 38, base_y + 25), 4)
            
            # Legs (bent)
            pygame.draw.line(screen, pants_color, (base_x + 18, base_y + 25), (base_x + 15, base_y + 35), 5)
            pygame.draw.line(screen, pants_color, (base_x + 22, base_y + 25), (base_x + 25, base_y + 35), 5)
        
        # Face features (adjust for sliding)
        if self.sliding:
            eye_y = base_y + 6
            eye_x_offset = -8
        elif self.ducking:
            eye_y = base_y + 8
            eye_x_offset = -5
        else:
            eye_y = base_y + 8
            eye_x_offset = 0
        
        # Draw facial expression
        self.draw_facial_expression(screen, base_x, base_y, eye_x_offset, eye_y)
    
    def draw_facial_expression(self, screen, base_x, base_y, eye_x_offset, eye_y):
        # Eye and mouth positions
        left_eye_x = base_x + 16 + eye_x_offset
        right_eye_x = base_x + 24 + eye_x_offset
        
        if self.sliding:
            mouth_y = base_y + 12
        elif self.ducking:
            mouth_y = base_y + 15
        else:
            mouth_y = base_y + 18
            
        # Draw eyes based on expression
        if self.expression == "happy":
            # Happy eyes with blinking animation
            blink = self.animation_frame % 180 > 175  # Blink every 3 seconds
            if not blink:
                pygame.draw.circle(screen, WHITE, (left_eye_x, eye_y), 3)
                pygame.draw.circle(screen, WHITE, (right_eye_x, eye_y), 3)
                pygame.draw.circle(screen, BLACK, (left_eye_x, eye_y), 1)
                pygame.draw.circle(screen, BLACK, (right_eye_x, eye_y), 1)
            else:
                # Closed eyes for blinking
                pygame.draw.line(screen, BLACK, (left_eye_x - 2, eye_y), (left_eye_x + 2, eye_y), 2)
                pygame.draw.line(screen, BLACK, (right_eye_x - 2, eye_y), (right_eye_x + 2, eye_y), 2)
            # Happy eyebrows
            pygame.draw.arc(screen, BLACK, (left_eye_x - 4, eye_y - 6, 8, 6), 0, math.pi, 1)
            pygame.draw.arc(screen, BLACK, (right_eye_x - 4, eye_y - 6, 8, 6), 0, math.pi, 1)
            
        elif self.expression == "excited":
            # Excited eyes - wide open
            pygame.draw.circle(screen, WHITE, (left_eye_x, eye_y), 4)
            pygame.draw.circle(screen, WHITE, (right_eye_x, eye_y), 4)
            pygame.draw.circle(screen, BLACK, (left_eye_x, eye_y), 2)
            pygame.draw.circle(screen, BLACK, (right_eye_x, eye_y), 2)
            # Excited eyebrows - raised
            pygame.draw.line(screen, BLACK, (left_eye_x - 3, eye_y - 7), (left_eye_x + 3, eye_y - 5), 2)
            pygame.draw.line(screen, BLACK, (right_eye_x - 3, eye_y - 5), (right_eye_x + 3, eye_y - 7), 2)
            
        elif self.expression == "focused":
            # Focused eyes - slightly squinted
            pygame.draw.ellipse(screen, WHITE, (left_eye_x - 3, eye_y - 1, 6, 3))
            pygame.draw.ellipse(screen, WHITE, (right_eye_x - 3, eye_y - 1, 6, 3))
            pygame.draw.circle(screen, BLACK, (left_eye_x, eye_y), 1)
            pygame.draw.circle(screen, BLACK, (right_eye_x, eye_y), 1)
            # Focused eyebrows - furrowed
            pygame.draw.line(screen, BLACK, (left_eye_x - 2, eye_y - 4), (left_eye_x + 2, eye_y - 6), 2)
            pygame.draw.line(screen, BLACK, (right_eye_x - 2, eye_y - 6), (right_eye_x + 2, eye_y - 4), 2)
            
        elif self.expression == "sad":
            # Sad eyes - droopy
            pygame.draw.ellipse(screen, WHITE, (left_eye_x - 2, eye_y, 4, 3))
            pygame.draw.ellipse(screen, WHITE, (right_eye_x - 2, eye_y, 4, 3))
            pygame.draw.circle(screen, BLACK, (left_eye_x, eye_y + 1), 1)
            pygame.draw.circle(screen, BLACK, (right_eye_x, eye_y + 1), 1)
            # Sad eyebrows
            pygame.draw.line(screen, BLACK, (left_eye_x - 3, eye_y - 4), (left_eye_x + 3, eye_y - 6), 2)
            pygame.draw.line(screen, BLACK, (right_eye_x - 3, eye_y - 6), (right_eye_x + 3, eye_y - 4), 2)
            # Tears
            if self.animation_frame % 60 < 30:  # Blinking tears
                pygame.draw.circle(screen, BLUE, (left_eye_x - 1, eye_y + 4), 1)
                pygame.draw.circle(screen, BLUE, (right_eye_x + 1, eye_y + 4), 1)
        
        # Draw mouth based on expression
        if self.expression == "happy":
            # Happy smile
            pygame.draw.arc(screen, BLACK, (base_x + 16 + eye_x_offset, mouth_y - 2, 8, 6), 0, math.pi, 2)
            
        elif self.expression == "excited":
            # Excited open mouth
            pygame.draw.ellipse(screen, BLACK, (base_x + 18 + eye_x_offset, mouth_y, 4, 6))
            pygame.draw.ellipse(screen, WHITE, (base_x + 19 + eye_x_offset, mouth_y + 1, 2, 4))
            
        elif self.expression == "focused":
            # Focused straight line
            pygame.draw.line(screen, BLACK, (base_x + 17 + eye_x_offset, mouth_y), 
                           (base_x + 23 + eye_x_offset, mouth_y), 2)
            
        elif self.expression == "sad":
            # Sad frown
            pygame.draw.arc(screen, BLACK, (base_x + 16 + eye_x_offset, mouth_y + 2, 8, 6), math.pi, 2 * math.pi, 2)
    
    def set_expression(self, expression):
        """Set the character's facial expression"""
        self.expression = expression
    
    def draw(self, screen):
        self.draw_human_character(screen)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        self.collected = False
        
    def update(self, scroll_speed):
        self.x -= scroll_speed
        
    def draw(self, screen):
        if not self.collected:
            # Draw coin as yellow circle
            pygame.draw.circle(screen, YELLOW, (self.x + 10, self.y + 10), 10)
            pygame.draw.circle(screen, BLACK, (self.x + 10, self.y + 10), 10, 2)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Monster:
    def __init__(self, x, y, monster_type='ground'):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 60 if monster_type == 'ground' else 40
        self.type = monster_type
        
    def update(self, scroll_speed):
        self.x -= scroll_speed
        
    def draw(self, screen):
        # Draw monster as red rectangle with spikes
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))
        
        # Draw spikes
        if self.type == 'ground':
            # Ground monster spikes
            points = [
                (self.x, self.y),
                (self.x + 25, self.y - 10),
                (self.x + 50, self.y),
                (self.x + 50, self.y + self.height),
                (self.x, self.y + self.height)
            ]
        else:
            # Flying monster
            points = [
                (self.x, self.y + 20),
                (self.x + 25, self.y),
                (self.x + 50, self.y + 20),
                (self.x + 25, self.y + 40)
            ]
        
        pygame.draw.polygon(screen, (150, 0, 0), points)
        
        # Draw eyes
        pygame.draw.circle(screen, WHITE, (self.x + 15, self.y + 15), 5)
        pygame.draw.circle(screen, WHITE, (self.x + 35, self.y + 15), 5)
        pygame.draw.circle(screen, BLACK, (self.x + 15, self.y + 15), 2)
        pygame.draw.circle(screen, BLACK, (self.x + 35, self.y + 15), 2)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Temple Run 2D - Python Game")
        self.clock = pygame.time.Clock()
        
        self.player = Player(100, SCREEN_HEIGHT - GROUND_HEIGHT - 60)
        self.coins = []
        self.monsters = []
        self.score = 0
        self.scroll_speed = 5
        self.game_over = False
        self.distance = 0
        
        # Spawn timer
        self.coin_spawn_timer = 0
        self.monster_spawn_timer = 0
        
        # Font for text
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        
    def spawn_coin(self):
        # Random height for coins
        y_positions = [
            SCREEN_HEIGHT - GROUND_HEIGHT - 30,  # Ground level
            SCREEN_HEIGHT - GROUND_HEIGHT - 80,  # Low jump height
            SCREEN_HEIGHT - GROUND_HEIGHT - 130, # High jump height
        ]
        y = random.choice(y_positions)
        self.coins.append(Coin(SCREEN_WIDTH, y))
        
    def spawn_monster(self):
        monster_types = ['ground', 'flying']
        monster_type = random.choice(monster_types)
        
        if monster_type == 'ground':
            y = SCREEN_HEIGHT - GROUND_HEIGHT - 60
        else:
            y = SCREEN_HEIGHT - GROUND_HEIGHT - 120
            
        self.monsters.append(Monster(SCREEN_WIDTH, y, monster_type))
    
    def update(self):
        if self.game_over:
            return
            
        self.player.update()
        self.distance += 1
        
        # Increase speed over time
        if self.distance % 500 == 0:
            self.scroll_speed += 0.2
        
        # Spawn coins
        self.coin_spawn_timer += 1
        if self.coin_spawn_timer > random.randint(80, 150):
            self.spawn_coin()
            self.coin_spawn_timer = 0
            
        # Spawn monsters
        self.monster_spawn_timer += 1
        if self.monster_spawn_timer > random.randint(150, 250):
            self.spawn_monster()
            self.monster_spawn_timer = 0
        
        # Update coins (with slide speed bonus)
        effective_scroll_speed = self.scroll_speed + self.player.slide_speed
        for coin in self.coins[:]:
            coin.update(effective_scroll_speed)
            
            # Check collision with player
            if not coin.collected and self.player.get_rect().colliderect(coin.get_rect()):
                coin.collected = True
                self.score += 1
                # Brief happy expression when collecting coin
                self.player.set_expression("excited")
                
            # Remove coins that are off screen
            if coin.x < -coin.width:
                self.coins.remove(coin)
        
        # Update monsters (with slide speed bonus)
        for monster in self.monsters[:]:
            monster.update(effective_scroll_speed)
            
            # Check for near misses (exciting moments)
            monster_rect = monster.get_rect()
            player_rect = self.player.get_rect()
            
            # Near miss detection - if monster is close but not touching
            if (abs(monster_rect.centerx - player_rect.centerx) < 60 and 
                abs(monster_rect.centery - player_rect.centery) < 40 and
                not player_rect.colliderect(monster_rect)):
                if not self.player.jumping and not self.player.sliding:
                    self.player.set_expression("focused")
            
            # Check collision with player
            if self.player.get_rect().colliderect(monster.get_rect()):
                self.game_over = True
                # Set sad expression when game ends
                self.player.set_expression("sad")
                
            # Remove monsters that are off screen
            if monster.x < -monster.width:
                self.monsters.remove(monster)
    
    def draw_background(self):
        # Sky
        self.screen.fill((135, 206, 235))  # Sky blue
        
        # Ground
        pygame.draw.rect(self.screen, BROWN, 
                        (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT))
        
        # Ground details
        for i in range(0, SCREEN_WIDTH, 50):
            pygame.draw.rect(self.screen, GRAY, 
                           (i, SCREEN_HEIGHT - GROUND_HEIGHT, 40, 10))
    
    def draw_ui(self):
        # Score
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (10, 10))
        
        # Distance
        distance_text = self.font.render(f"Distance: {self.distance//10}m", True, BLACK)
        self.screen.blit(distance_text, (10, 50))
        
        # Speed
        speed_text = self.font.render(f"Speed: {self.scroll_speed:.1f}", True, BLACK)
        self.screen.blit(speed_text, (10, 90))
        
        # Instructions
        if not self.game_over:
            inst_text1 = self.font.render("SPACE: Jump, DOWN: Duck, S: Slide", True, BLACK)
            self.screen.blit(inst_text1, (SCREEN_WIDTH - 400, 10))
            
        # Sliding indicator
        if self.player.sliding:
            slide_text = self.font.render(f"SLIDING! Speed Boost: +{self.player.slide_speed:.1f}", True, PURPLE)
            self.screen.blit(slide_text, (SCREEN_WIDTH - 350, 50))
            
        # Expression indicator
        expression_colors = {
            "happy": GREEN,
            "excited": YELLOW, 
            "focused": PURPLE,
            "sad": RED
        }
        expression_text = self.font.render(f"Mood: {self.player.expression.title()}", True, 
                                         expression_colors.get(self.player.expression, BLACK))
        self.screen.blit(expression_text, (10, 130))
    
    def draw_game_over(self):
        # Game over overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        game_over_text = self.big_font.render("GAME OVER", True, RED)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        self.screen.blit(game_over_text, text_rect)
        
        # Final score
        final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(final_score_text, score_rect)
        
        # Restart instruction
        restart_text = self.font.render("Press R to Restart or ESC to Quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50))
        self.screen.blit(restart_text, restart_rect)
    
    def reset_game(self):
        self.player = Player(100, SCREEN_HEIGHT - GROUND_HEIGHT - 60)
        self.coins = []
        self.monsters = []
        self.score = 0
        self.scroll_speed = 5
        self.game_over = False
        self.distance = 0
        self.coin_spawn_timer = 0
        self.monster_spawn_timer = 0
    
    def run(self):
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r and self.game_over:
                        self.reset_game()
            
            self.update()
            
            # Draw everything
            self.draw_background()
            
            # Draw game objects
            self.player.draw(self.screen)
            
            for coin in self.coins:
                coin.draw(self.screen)
                
            for monster in self.monsters:
                monster.draw(self.screen)
            
            self.draw_ui()
            
            if self.game_over:
                self.draw_game_over()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()