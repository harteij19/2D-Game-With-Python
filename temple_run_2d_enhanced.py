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
ORANGE = (255, 165, 0)

class Particle:
    def __init__(self, x, y, color, vel_x, vel_y, life):
        self.x = x
        self.y = y
        self.color = color
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.life = life
        self.max_life = life
        
    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.2  # Gravity
        self.life -= 1
        
    def draw(self, screen):
        if self.life > 0:
            alpha = int(255 * (self.life / self.max_life))
            color = (*self.color, alpha)
            size = max(1, int(3 * (self.life / self.max_life)))
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 60
        self.vel_y = 0
        self.jumping = False
        self.ducking = False
        self.ground_y = SCREEN_HEIGHT - GROUND_HEIGHT - self.height
        self.duck_height = 30
        self.animation_frame = 0
        self.run_cycle = 0
        self.bob_offset = 0
        self.trail_particles = []
        self.prev_jumping = False
        
    def update(self):
        keys = pygame.key.get_pressed()
        
        # Jump
        if keys[pygame.K_SPACE] and not self.jumping and not self.ducking:
            self.vel_y = -15
            self.jumping = True
            
        # Duck
        if keys[pygame.K_DOWN]:
            if not self.jumping:
                self.ducking = True
                self.height = self.duck_height
        else:
            self.ducking = False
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
                
        # Animation updates
        self.animation_frame += 1
        self.run_cycle += 0.3
        
        # Running bob effect
        if not self.jumping:
            self.bob_offset = int(math.sin(self.run_cycle) * 2)
        
        # Update trail particles
        if self.animation_frame % 5 == 0:  # Add trail every 5 frames
            self.trail_particles.append({
                'x': self.x + self.width // 2,
                'y': self.y + self.height,
                'life': 20,
                'alpha': 100
            })
        
        # Update existing trail particles
        for particle in self.trail_particles[:]:
            particle['life'] -= 1
            particle['alpha'] -= 5
            particle['x'] -= 2  # Move particles backward
            if particle['life'] <= 0:
                self.trail_particles.remove(particle)
        
        # Add footstep particles when running on ground
        if not self.jumping and self.animation_frame % 15 == 0:
            for i in range(3):
                self.trail_particles.append({
                    'x': self.x + random.randint(5, 35),
                    'y': self.y + self.height + random.randint(0, 5),
                    'life': 25,
                    'alpha': 80,
                    'type': 'dust'
                })
    
    def draw_human_character(self, screen):
        # Calculate positions
        base_x = self.x
        base_y = self.y + self.bob_offset
        
        if self.ducking:
            base_y = self.y + 20  # Lower position when ducking
        
        # Body colors
        skin_color = (255, 220, 177)  # Light skin tone
        shirt_color = BLUE if not self.ducking else GREEN
        pants_color = (50, 50, 150)
        shoe_color = BLACK
        
        # Draw motion trail and effects
        for particle in self.trail_particles:
            if particle['alpha'] > 0:
                if particle.get('type') == 'dust':
                    # Dust particles (brown/gray)
                    dust_surface = pygame.Surface((4, 4))
                    dust_surface.set_alpha(particle['alpha'])
                    dust_surface.fill((139, 115, 85))
                    screen.blit(dust_surface, (particle['x'] - 2, particle['y'] - 2))
                else:
                    # Speed trail (blue)
                    trail_surface = pygame.Surface((6, 6))
                    trail_surface.set_alpha(particle['alpha'])
                    trail_surface.fill((0, 150, 255))
                    screen.blit(trail_surface, (particle['x'] - 3, particle['y'] - 3))
        
        if not self.ducking:
            # Normal standing/running pose
            # Head
            pygame.draw.circle(screen, skin_color, (base_x + 20, base_y + 12), 12)
            
            # Hair with highlight
            pygame.draw.arc(screen, (101, 67, 33), (base_x + 8, base_y, 24, 20), 0, math.pi, 3)
            pygame.draw.arc(screen, (130, 85, 45), (base_x + 10, base_y + 2, 20, 16), 0, math.pi, 2)
            
            # Body (torso) with shading
            pygame.draw.rect(screen, shirt_color, (base_x + 12, base_y + 24, 16, 20))
            shade_color = (max(0, shirt_color[0]-20), max(0, shirt_color[1]-20), max(0, shirt_color[2]-20))
            pygame.draw.rect(screen, shade_color, (base_x + 24, base_y + 24, 4, 20))
            
            # Arms with running motion
            arm_swing = int(math.sin(self.run_cycle) * 8)
            # Left arm (upper)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 12, base_y + 28), 
                           (base_x + 6, base_y + 35 + arm_swing), 4)
            # Left arm (lower)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 6, base_y + 35 + arm_swing), 
                           (base_x + 4, base_y + 40 + arm_swing), 3)
            
            # Right arm (upper)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 28, base_y + 28), 
                           (base_x + 34, base_y + 35 - arm_swing), 4)
            # Right arm (lower)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 34, base_y + 35 - arm_swing), 
                           (base_x + 36, base_y + 40 - arm_swing), 3)
            
            # Legs with enhanced running motion
            leg_swing = int(math.sin(self.run_cycle) * 6)
            leg_lift = int(abs(math.sin(self.run_cycle)) * 4)
            
            # Left leg (thigh)
            pygame.draw.line(screen, pants_color, 
                           (base_x + 16, base_y + 44), 
                           (base_x + 14 + leg_swing, base_y + 55 - leg_lift), 5)
            # Left leg (shin)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 14 + leg_swing, base_y + 55 - leg_lift), 
                           (base_x + 12 + leg_swing, base_y + 65 - leg_lift), 3)
            
            # Right leg (thigh)  
            pygame.draw.line(screen, pants_color, 
                           (base_x + 24, base_y + 44), 
                           (base_x + 26 - leg_swing, base_y + 55 + leg_lift), 5)
            # Right leg (shin)
            pygame.draw.line(screen, skin_color, 
                           (base_x + 26 - leg_swing, base_y + 55 + leg_lift), 
                           (base_x + 28 - leg_swing, base_y + 65 + leg_lift), 3)
            
            # Feet with motion
            pygame.draw.ellipse(screen, shoe_color, 
                              (base_x + 8 + leg_swing, base_y + 63 - leg_lift, 12, 6))
            pygame.draw.ellipse(screen, shoe_color, 
                              (base_x + 24 - leg_swing, base_y + 63 + leg_lift, 12, 6))
        else:
            # Ducking/sliding pose with motion effects
            # Head (lower)
            pygame.draw.circle(screen, skin_color, (base_x + 15, base_y + 8), 10)
            
            # Hair
            pygame.draw.arc(screen, (101, 67, 33), (base_x + 5, base_y - 2, 20, 16), 0, math.pi, 3)
            
            # Body (horizontal with motion lines)
            pygame.draw.ellipse(screen, shirt_color, (base_x + 8, base_y + 15, 25, 12))
            
            # Motion lines for sliding effect
            for i in range(3):
                line_x = base_x - 10 - i * 8
                line_color = (min(255, shirt_color[0] + 50), min(255, shirt_color[1] + 50), min(255, shirt_color[2] + 50))
                pygame.draw.line(screen, line_color, 
                               (line_x, base_y + 20), (line_x + 15, base_y + 20), 2)
            
            # Arms (supporting slide)
            pygame.draw.line(screen, skin_color, (base_x + 8, base_y + 18), (base_x + 2, base_y + 25), 4)
            pygame.draw.line(screen, skin_color, (base_x + 32, base_y + 18), (base_x + 38, base_y + 25), 4)
            
            # Legs (bent)
            pygame.draw.line(screen, pants_color, (base_x + 18, base_y + 25), (base_x + 15, base_y + 35), 5)
            pygame.draw.line(screen, pants_color, (base_x + 22, base_y + 25), (base_x + 25, base_y + 35), 5)
        
        # Face features with expressions
        eye_y = base_y + 8 if self.ducking else base_y + 8
        eye_x_offset = -5 if self.ducking else 0
        
        # Eyes with blink animation
        blink = self.animation_frame % 120 > 115  # Blink every 2 seconds
        if not blink:
            pygame.draw.circle(screen, WHITE, (base_x + 16 + eye_x_offset, eye_y), 3)
            pygame.draw.circle(screen, WHITE, (base_x + 24 + eye_x_offset, eye_y), 3)
            pygame.draw.circle(screen, BLACK, (base_x + 17 + eye_x_offset, eye_y), 1)
            pygame.draw.circle(screen, BLACK, (base_x + 25 + eye_x_offset, eye_y), 1)
        else:
            # Closed eyes
            pygame.draw.line(screen, BLACK, 
                           (base_x + 14 + eye_x_offset, eye_y), 
                           (base_x + 18 + eye_x_offset, eye_y), 2)
            pygame.draw.line(screen, BLACK, 
                           (base_x + 22 + eye_x_offset, eye_y), 
                           (base_x + 26 + eye_x_offset, eye_y), 2)
        
        # Mouth with different expressions
        mouth_y = base_y + 15 if self.ducking else base_y + 18
        if self.jumping:
            # Excited expression when jumping
            pygame.draw.circle(screen, BLACK, (base_x + 20 + eye_x_offset, mouth_y), 2)
        else:
            # Normal smile
            pygame.draw.arc(screen, BLACK, (base_x + 16 + eye_x_offset, mouth_y - 2, 8, 6), 0, math.pi, 1)
    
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
        self.rotation = 0
        
    def update(self, scroll_speed):
        self.x -= scroll_speed
        self.rotation += 5
        
    def draw(self, screen):
        if not self.collected:
            # Rotating coin effect
            offset = int(math.sin(math.radians(self.rotation)) * 3)
            pygame.draw.ellipse(screen, YELLOW, 
                              (self.x + offset, self.y, self.width - abs(offset), self.height))
            pygame.draw.ellipse(screen, ORANGE, 
                              (self.x + offset + 2, self.y + 2, self.width - abs(offset) - 4, self.height - 4))
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.width = 25
        self.height = 25
        self.type = power_type  # 'shield', 'double_coins', 'slow_time'
        self.collected = False
        self.animation = 0
        
    def update(self, scroll_speed):
        self.x -= scroll_speed
        self.animation += 1
        
    def draw(self, screen):
        if not self.collected:
            # Pulsing effect
            pulse = int(math.sin(self.animation * 0.2) * 3)
            size_mod = pulse
            
            if self.type == 'shield':
                color = BLUE
                # Draw shield shape
                pygame.draw.circle(screen, color, 
                                 (self.x + 12, self.y + 12), 12 + size_mod)
                pygame.draw.circle(screen, WHITE, 
                                 (self.x + 12, self.y + 12), 8 + size_mod)
            elif self.type == 'double_coins':
                color = YELLOW
                # Draw double coin
                pygame.draw.circle(screen, color, 
                                 (self.x + 8, self.y + 12), 8 + size_mod)
                pygame.draw.circle(screen, color, 
                                 (self.x + 17, self.y + 12), 8 + size_mod)
            elif self.type == 'slow_time':
                color = PURPLE
                # Draw clock-like shape
                pygame.draw.circle(screen, color, 
                                 (self.x + 12, self.y + 12), 12 + size_mod)
                pygame.draw.line(screen, WHITE, 
                               (self.x + 12, self.y + 12), 
                               (self.x + 12, self.y + 5), 3)
                pygame.draw.line(screen, WHITE, 
                               (self.x + 12, self.y + 12), 
                               (self.x + 18, self.y + 12), 2)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Monster:
    def __init__(self, x, y, monster_type='ground'):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 60 if monster_type == 'ground' else 40
        self.type = monster_type
        self.animation = 0
        
    def update(self, scroll_speed):
        self.x -= scroll_speed
        self.animation += 1
        
    def draw(self, screen):
        # Animated monster
        bounce = int(math.sin(self.animation * 0.2) * 2)
        
        # Body
        pygame.draw.rect(screen, RED, (self.x, self.y + bounce, self.width, self.height))
        
        # Spikes with animation
        if self.type == 'ground':
            for i in range(3):
                spike_x = self.x + i * 15 + 10
                spike_height = 15 + int(math.sin(self.animation * 0.1 + i) * 3)
                points = [
                    (spike_x, self.y + bounce),
                    (spike_x + 5, self.y + bounce - spike_height),
                    (spike_x + 10, self.y + bounce)
                ]
                pygame.draw.polygon(screen, (150, 0, 0), points)
        
        # Eyes with glow effect
        eye_glow = int(math.sin(self.animation * 0.3) * 2)
        pygame.draw.circle(screen, (255, 100, 100), (self.x + 15, self.y + 15 + bounce), 6 + eye_glow)
        pygame.draw.circle(screen, (255, 100, 100), (self.x + 35, self.y + 15 + bounce), 6 + eye_glow)
        pygame.draw.circle(screen, WHITE, (self.x + 15, self.y + 15 + bounce), 4)
        pygame.draw.circle(screen, WHITE, (self.x + 35, self.y + 15 + bounce), 4)
        pygame.draw.circle(screen, RED, (self.x + 15, self.y + 15 + bounce), 2)
        pygame.draw.circle(screen, RED, (self.x + 35, self.y + 15 + bounce), 2)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Temple Run 2D - Enhanced Python Game")
        self.clock = pygame.time.Clock()
        
        self.player = Player(100, SCREEN_HEIGHT - GROUND_HEIGHT - 60)
        self.coins = []
        self.monsters = []
        self.powerups = []
        self.particles = []
        self.score = 0
        self.scroll_speed = 5
        self.game_over = False
        self.distance = 0
        
        # Power-up effects
        self.shield_active = False
        self.shield_timer = 0
        self.double_coins = False
        self.double_coins_timer = 0
        self.slow_time = False
        self.slow_time_timer = 0
        
        # Spawn timers
        self.coin_spawn_timer = 0
        self.monster_spawn_timer = 0
        self.powerup_spawn_timer = 0
        
        # Camera and motion effects
        self.camera_shake = 0
        self.camera_offset_x = 0
        self.camera_offset_y = 0
        self.landing_shake = 0
        
        # Background elements
        self.bg_elements = []
        self.create_background_elements()
        
        # Fonts
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.small_font = pygame.font.Font(None, 24)
        
    def create_background_elements(self):
        # Create clouds and other background elements
        for i in range(5):
            self.bg_elements.append({
                'type': 'cloud',
                'x': random.randint(0, SCREEN_WIDTH * 2),
                'y': random.randint(50, 200),
                'speed': random.uniform(0.5, 1.5)
            })
            
    def spawn_coin(self):
        y_positions = [
            SCREEN_HEIGHT - GROUND_HEIGHT - 30,
            SCREEN_HEIGHT - GROUND_HEIGHT - 80,
            SCREEN_HEIGHT - GROUND_HEIGHT - 130,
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
        
    def spawn_powerup(self):
        power_types = ['shield', 'double_coins', 'slow_time']
        power_type = random.choice(power_types)
        y = SCREEN_HEIGHT - GROUND_HEIGHT - 100
        self.powerups.append(PowerUp(SCREEN_WIDTH, y, power_type))
        
    def create_coin_particles(self, x, y):
        for _ in range(8):
            self.particles.append(Particle(
                x, y, YELLOW,
                random.uniform(-3, 3),
                random.uniform(-5, -1),
                30
            ))
    
    def update(self):
        if self.game_over:
            return
            
        self.player.update()
        self.distance += 1
        
        # Update power-up timers
        if self.shield_active:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.shield_active = False
                
        if self.double_coins:
            self.double_coins_timer -= 1
            if self.double_coins_timer <= 0:
                self.double_coins = False
                
        if self.slow_time:
            self.slow_time_timer -= 1
            if self.slow_time_timer <= 0:
                self.slow_time = False
        
        # Adjust scroll speed based on slow time
        current_scroll_speed = self.scroll_speed
        if self.slow_time:
            current_scroll_speed *= 0.5
            
        # Increase speed over time
        if self.distance % 500 == 0:
            self.scroll_speed += 0.2
        
        # Update background elements
        for element in self.bg_elements:
            element['x'] -= element['speed']
            if element['x'] < -100:
                element['x'] = SCREEN_WIDTH + random.randint(50, 200)
        
        # Spawn objects
        self.coin_spawn_timer += 1
        if self.coin_spawn_timer > random.randint(60, 120):
            self.spawn_coin()
            self.coin_spawn_timer = 0
            
        self.monster_spawn_timer += 1
        if self.monster_spawn_timer > random.randint(150, 250):
            self.spawn_monster()
            self.monster_spawn_timer = 0
            
        self.powerup_spawn_timer += 1
        if self.powerup_spawn_timer > random.randint(500, 800):
            self.spawn_powerup()
            self.powerup_spawn_timer = 0
        
        # Update coins
        for coin in self.coins[:]:
            coin.update(current_scroll_speed)
            
            if not coin.collected and self.player.get_rect().colliderect(coin.get_rect()):
                coin.collected = True
                coin_value = 2 if self.double_coins else 1
                self.score += coin_value
                self.create_coin_particles(coin.x, coin.y)
                
            if coin.x < -coin.width:
                self.coins.remove(coin)
        
        # Update power-ups
        for powerup in self.powerups[:]:
            powerup.update(current_scroll_speed)
            
            if not powerup.collected and self.player.get_rect().colliderect(powerup.get_rect()):
                powerup.collected = True
                if powerup.type == 'shield':
                    self.shield_active = True
                    self.shield_timer = 300  # 5 seconds at 60 FPS
                elif powerup.type == 'double_coins':
                    self.double_coins = True
                    self.double_coins_timer = 600  # 10 seconds
                elif powerup.type == 'slow_time':
                    self.slow_time = True
                    self.slow_time_timer = 300  # 5 seconds
                    
            if powerup.x < -powerup.width:
                self.powerups.remove(powerup)
        
        # Update monsters
        for monster in self.monsters[:]:
            monster.update(current_scroll_speed)
            
            if self.player.get_rect().colliderect(monster.get_rect()):
                if not self.shield_active:
                    self.game_over = True
                    self.camera_shake = 15  # Add screen shake on death
                else:
                    # Remove monster if player has shield
                    self.monsters.remove(monster)
                    self.camera_shake = 8  # Small shake when shield blocks
                    continue
                    
            if monster.x < -monster.width:
                self.monsters.remove(monster)
        
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if particle.life <= 0:
                self.particles.remove(particle)
        
        # Update camera effects
        if self.camera_shake > 0:
            self.camera_shake -= 1
            self.camera_offset_x = random.randint(-self.camera_shake, self.camera_shake)
            self.camera_offset_y = random.randint(-self.camera_shake, self.camera_shake)
        else:
            self.camera_offset_x = 0
            self.camera_offset_y = 0
        
        # Check for landing shake
        if hasattr(self.player, 'prev_jumping') and self.player.prev_jumping and not self.player.jumping:
            self.camera_shake = 5
        self.player.prev_jumping = self.player.jumping
    
    def draw_background(self):
        # Apply camera offset for all drawing
        offset_x = self.camera_offset_x
        offset_y = self.camera_offset_y
        
        # Sky gradient
        for y in range(SCREEN_HEIGHT - GROUND_HEIGHT):
            color_intensity = int(135 + (y / (SCREEN_HEIGHT - GROUND_HEIGHT)) * 50)
            color = (color_intensity, 206, 235)
            pygame.draw.line(self.screen, color, 
                           (offset_x, y + offset_y), 
                           (SCREEN_WIDTH + offset_x, y + offset_y))
        
        # Draw clouds
        for element in self.bg_elements:
            if element['type'] == 'cloud':
                x, y = int(element['x'] + offset_x), int(element['y'] + offset_y)
                # Simple cloud shape with parallax
                pygame.draw.circle(self.screen, WHITE, (x, y), 20)
                pygame.draw.circle(self.screen, WHITE, (x + 15, y), 25)
                pygame.draw.circle(self.screen, WHITE, (x + 30, y), 20)
        
        # Ground
        pygame.draw.rect(self.screen, BROWN, 
                        (offset_x, SCREEN_HEIGHT - GROUND_HEIGHT + offset_y, 
                         SCREEN_WIDTH, GROUND_HEIGHT))
        
        # Ground texture with motion
        for i in range(-30, SCREEN_WIDTH + 30, 30):
            ground_offset = int((self.distance * 0.1) % 30)
            pygame.draw.rect(self.screen, GRAY, 
                           (i - ground_offset + offset_x, 
                            SCREEN_HEIGHT - GROUND_HEIGHT + offset_y, 25, 8))
            
        # Add dynamic ground cracks for visual interest
        crack_offset = int((self.distance * 0.05) % 100)
        for i in range(-100, SCREEN_WIDTH + 100, 100):
            crack_x = i - crack_offset + offset_x
            crack_y = SCREEN_HEIGHT - GROUND_HEIGHT + offset_y
            pygame.draw.line(self.screen, (80, 40, 20), 
                           (crack_x, crack_y), 
                           (crack_x + random.randint(10, 20), crack_y + random.randint(5, 15)), 2)
    
    def draw_ui(self):
        # Score with glow effect
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (12, 12))
        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (10, 10))
        
        # Distance
        distance_text = self.font.render(f"Distance: {self.distance//10}m", True, BLACK)
        self.screen.blit(distance_text, (10, 50))
        
        # Speed
        speed_text = self.font.render(f"Speed: {self.scroll_speed:.1f}", True, BLACK)
        self.screen.blit(speed_text, (10, 90))
        
        # Power-up status
        y_offset = 130
        if self.shield_active:
            shield_text = self.small_font.render(f"Shield: {self.shield_timer//60 + 1}s", True, BLUE)
            self.screen.blit(shield_text, (10, y_offset))
            y_offset += 25
            
        if self.double_coins:
            double_text = self.small_font.render(f"Double Coins: {self.double_coins_timer//60 + 1}s", True, YELLOW)
            self.screen.blit(double_text, (10, y_offset))
            y_offset += 25
            
        if self.slow_time:
            slow_text = self.small_font.render(f"Slow Time: {self.slow_time_timer//60 + 1}s", True, PURPLE)
            self.screen.blit(slow_text, (10, y_offset))
        
        # Instructions
        if not self.game_over:
            inst_text = self.font.render("SPACE: Jump, DOWN: Duck", True, BLACK)
            self.screen.blit(inst_text, (SCREEN_WIDTH - 300, 10))
    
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
        
        # Final distance
        final_distance_text = self.font.render(f"Distance: {self.distance//10}m", True, WHITE)
        distance_rect = final_distance_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 30))
        self.screen.blit(final_distance_text, distance_rect)
        
        # Restart instruction
        restart_text = self.font.render("Press R to Restart or ESC to Quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 70))
        self.screen.blit(restart_text, restart_rect)
    
    def reset_game(self):
        self.player = Player(100, SCREEN_HEIGHT - GROUND_HEIGHT - 60)
        self.coins = []
        self.monsters = []
        self.powerups = []
        self.particles = []
        self.score = 0
        self.scroll_speed = 5
        self.game_over = False
        self.distance = 0
        
        # Reset power-ups
        self.shield_active = False
        self.shield_timer = 0
        self.double_coins = False
        self.double_coins_timer = 0
        self.slow_time = False
        self.slow_time_timer = 0
        
        # Reset timers
        self.coin_spawn_timer = 0
        self.monster_spawn_timer = 0
        self.powerup_spawn_timer = 0
    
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
            
            # Apply camera offset to player position temporarily for drawing
            original_player_x = self.player.x
            original_player_y = self.player.y
            self.player.x += self.camera_offset_x
            self.player.y += self.camera_offset_y
            
            # Draw shield effect
            if self.shield_active:
                shield_alpha = int(100 + 50 * math.sin(self.shield_timer * 0.2))
                shield_surface = pygame.Surface((self.player.width + 20, self.player.height + 20))
                shield_surface.set_alpha(shield_alpha)
                shield_surface.fill(BLUE)
                self.screen.blit(shield_surface, (self.player.x - 10, self.player.y - 10))
            
            # Draw game objects with camera offset
            self.player.draw(self.screen)
            
            # Restore player position
            self.player.x = original_player_x
            self.player.y = original_player_y
            
            for coin in self.coins:
                original_coin_x = coin.x
                coin.x += self.camera_offset_x
                coin.draw(self.screen)
                coin.x = original_coin_x
                
            for powerup in self.powerups:
                original_powerup_x = powerup.x
                powerup.x += self.camera_offset_x
                powerup.draw(self.screen)
                powerup.x = original_powerup_x
                
            for monster in self.monsters:
                original_monster_x = monster.x
                monster.x += self.camera_offset_x
                monster.draw(self.screen)
                monster.x = original_monster_x
            
            # Draw particles with camera offset
            for particle in self.particles:
                original_particle_x = particle.x
                particle.x += self.camera_offset_x
                particle.draw(self.screen)
                particle.x = original_particle_x
            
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