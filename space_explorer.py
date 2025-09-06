import tkinter as tk
import random
import time
import math

# Game configuration
CONFIG = {
    'player_speed': 5,
    'star_speed': 2,
    'asteroid_speed': 3,
    'star_spawn_rate': 1500,  # milliseconds
    'asteroid_spawn_rate': 2000,  # milliseconds
    'max_health': 100,
    'star_value': 5,
    'asteroid_damage': 10,
    'win_score': 100
}

# Colors
WHITE = "#FFFFFF"
BLACK = "#000000"
BLUE = "#4A54FF"
YELLOW = "#FFFF00"
GRAY = "#808080"
GREEN = "#4AFF54"
RED = "#FF4A54"

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

class SpaceExplorer:
    def __init__(self, root):
        self.root = root
        self.root.title("Space Explorer")
        self.root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=BLACK)
        
        # Create canvas
        self.canvas = tk.Canvas(root, width=SCREEN_WIDTH, height=SCREEN_HEIGHT, bg=BLACK, highlightthickness=0)
        self.canvas.pack()
        
        # Game state
        self.state = "menu"  # menu, playing, game_over
        self.score = 0
        self.health = CONFIG['max_health']
        self.stars = []
        self.asteroids = []
        self.background_stars = []
        self.last_star_spawn = 0
        self.last_asteroid_spawn = 0
        self.keys_pressed = set()
        self.konami_code = ["Up", "Up", "Down", "Down", "Left", "Right", "Left", "Right", "b", "a"]
        self.konami_index = 0
        
        # Create background stars
        for _ in range(100):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(1, 3)
            speed = random.uniform(0.1, 0.5)
            star = self.canvas.create_oval(x, y, x + size, y + size, fill=WHITE, outline="")
            self.background_stars.append({"id": star, "speed": speed})
        
        # Create player
        self.player = None
        self.player_x = SCREEN_WIDTH // 2
        self.player_y = SCREEN_HEIGHT - 100
        self.player_width = 50
        self.player_height = 50
        self.player_flash_timer = 0
        
        # Bind keys
        self.root.bind("<KeyPress>", self.key_press)
        self.root.bind("<KeyRelease>", self.key_release)
        
        # Start the game loop
        self.show_menu()
        self.update()
    
    def key_press(self, event):
        key = event.keysym
        self.keys_pressed.add(key)
        
        # Check for Konami code
        if key == self.konami_code[self.konami_index]:
            self.konami_index += 1
            if self.konami_index == len(self.konami_code):
                # Activate cheat mode
                CONFIG['player_speed'] = 8
                CONFIG['star_value'] = 10
                CONFIG['asteroid_damage'] = 5
                self.konami_index = 0
        else:
            self.konami_index = 0
        
        # Handle escape key
        if key == "Escape":
            if self.state == "playing":
                self.state = "menu"
                self.show_menu()
    
    def key_release(self, event):
        key = event.keysym
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)
    
    def show_menu(self):
        self.canvas.delete("all")
        
        # Recreate background stars
        self.background_stars = []
        for _ in range(100):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(1, 3)
            speed = random.uniform(0.1, 0.5)
            star = self.canvas.create_oval(x, y, x + size, y + size, fill=WHITE, outline="")
            self.background_stars.append({"id": star, "speed": speed})
        
        # Draw title
        self.canvas.create_text(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4, 
                               text="Space Explorer", fill=BLUE, 
                               font=("Arial", 48), tags="menu")
        
        # Draw description
        self.canvas.create_text(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 60, 
                               text="Navigate through space, collect stars, and avoid asteroids!", 
                               fill=WHITE, font=("Arial", 14), tags="menu")
        
        # Draw start button
        button_x = SCREEN_WIDTH // 2 - 100
        button_y = SCREEN_HEIGHT // 2 + 50
        button_width = 200
        button_height = 50
        
        self.canvas.create_rectangle(button_x, button_y, 
                                    button_x + button_width, button_y + button_height, 
                                    fill=BLUE, outline="#5A64FF", width=2, tags="menu")
        
        self.canvas.create_text(SCREEN_WIDTH // 2, button_y + button_height // 2, 
                               text="Start Game", fill=WHITE, 
                               font=("Arial", 20), tags="menu")
        
        # Make button clickable
        self.canvas.tag_bind("menu", "<Button-1>", lambda event: self.start_game())
        
        # Draw instructions
        instructions = [
            "How to Play:",
            "Use arrow keys or WASD to move your spaceship",
            "Collect stars to gain points",
            "Avoid asteroids or you'll lose health",
            "Reach 100 points to win!"
        ]
        
        instruction_box_x = SCREEN_WIDTH // 2 - 250
        instruction_box_y = SCREEN_HEIGHT // 2 + 120
        instruction_box_width = 500
        instruction_box_height = 200
        
        self.canvas.create_rectangle(instruction_box_x, instruction_box_y, 
                                    instruction_box_x + instruction_box_width, 
                                    instruction_box_y + instruction_box_height, 
                                    fill=BLACK, outline=BLUE, width=2, tags="menu")
        
        for i, line in enumerate(instructions):
            if i == 0:
                self.canvas.create_text(SCREEN_WIDTH // 2, instruction_box_y + 30, 
                                       text=line, fill=BLUE, 
                                       font=("Arial", 20), tags="menu")
            else:
                self.canvas.create_text(SCREEN_WIDTH // 2, instruction_box_y + 30 + i * 30, 
                                       text=line, fill=WHITE, 
                                       font=("Arial", 14), tags="menu")
    
    def start_game(self):
        self.state = "playing"
        self.score = 0
        self.health = CONFIG['max_health']
        self.stars = []
        self.asteroids = []
        self.last_star_spawn = time.time() * 1000
        self.last_asteroid_spawn = time.time() * 1000
        self.player_x = SCREEN_WIDTH // 2
        self.player_y = SCREEN_HEIGHT - 100
        self.player_flash_timer = 0
        
        # Clear canvas except background stars
        self.canvas.delete("menu", "game", "hud")
        
        # Create player
        self.create_player()
        
        # Create HUD
        self.update_hud()
    
    def create_player(self):
        # Create a simple spaceship shape
        self.player = self.canvas.create_polygon(
            self.player_x, self.player_y - 25,
            self.player_x + 25, self.player_y + 25,
            self.player_x, self.player_y + 10,
            self.player_x - 25, self.player_y + 25,
            fill=BLUE, outline="", tags="game"
        )
    
    def update_player_position(self):
        # Move player based on keys pressed
        if "Left" in self.keys_pressed or "a" in self.keys_pressed:
            self.player_x -= CONFIG['player_speed']
        if "Right" in self.keys_pressed or "d" in self.keys_pressed:
            self.player_x += CONFIG['player_speed']
        if "Up" in self.keys_pressed or "w" in self.keys_pressed:
            self.player_y -= CONFIG['player_speed']
        if "Down" in self.keys_pressed or "s" in self.keys_pressed:
            self.player_y += CONFIG['player_speed']
        
        # Keep player within bounds
        self.player_x = max(25, min(self.player_x, SCREEN_WIDTH - 25))
        self.player_y = max(25, min(self.player_y, SCREEN_HEIGHT - 25))
        
        # Update player position
        if self.player:
            # Only draw player if not flashing or on even flash frames
            if self.player_flash_timer <= 0 or self.player_flash_timer % 6 >= 3:
                self.canvas.delete(self.player)
                self.create_player()
            else:
                self.canvas.delete(self.player)
                self.player = None
        else:
            if self.player_flash_timer <= 0 or self.player_flash_timer % 6 >= 3:
                self.create_player()
        
        # Update flash timer
        if self.player_flash_timer > 0:
            self.player_flash_timer -= 1
    
    def spawn_star(self):
        # Create a simple star shape
        x = random.randint(15, SCREEN_WIDTH - 15)
        y = -15
        
        # Create a star polygon
        points = []
        for i in range(10):
            angle = math.pi / 5 * i
            radius = 15 if i % 2 == 0 else 6
            points.append(x + radius * math.sin(angle))
            points.append(y + radius * math.cos(angle))
        
        star_id = self.canvas.create_polygon(points, fill=YELLOW, outline="", tags="game")
        
        self.stars.append({
            "id": star_id,
            "x": x,
            "y": y,
            "width": 30,
            "height": 30,
            "collected": False,
            "collect_animation": 0
        })
    
    def spawn_asteroid(self):
        # Create a simple asteroid shape
        x = random.randint(20, SCREEN_WIDTH - 20)
        y = -20
        
        asteroid_id = self.canvas.create_oval(x - 20, y - 20, x + 20, y + 20, 
                                           fill=GRAY, outline="#666666", tags="game")
        
        # Add some craters
        crater1 = self.canvas.create_oval(x - 15, y - 15, x - 5, y - 5, 
                                        fill="#666666", outline="", tags="game")
        crater2 = self.canvas.create_oval(x + 5, y - 10, x + 19, y + 4, 
                                        fill="#666666", outline="", tags="game")
        crater3 = self.canvas.create_oval(x - 10, y + 5, x + 4, y + 19, 
                                        fill="#666666", outline="", tags="game")
        
        self.asteroids.append({
            "id": asteroid_id,
            "craters": [crater1, crater2, crater3],
            "x": x,
            "y": y,
            "width": 40,
            "height": 40
        })
    
    def update_stars(self):
        for i in range(len(self.stars) - 1, -1, -1):
            star = self.stars[i]
            
            if star["collected"]:
                # Handle collection animation
                star["collect_animation"] += 1
                if star["collect_animation"] >= 10:
                    self.canvas.delete(star["id"])
                    self.stars.pop(i)
                else:
                    # Scale and fade the star during collection
                    scale = 1 + (star["collect_animation"] / 5)
                    self.canvas.scale(star["id"], star["x"], star["y"], scale, scale)
                    # No easy way to fade in tkinter, so we'll just scale
            else:
                # Move star down
                star["y"] += CONFIG['star_speed']
                self.canvas.move(star["id"], 0, CONFIG['star_speed'])
                
                # Remove if off screen
                if star["y"] > SCREEN_HEIGHT + 15:
                    self.canvas.delete(star["id"])
                    self.stars.pop(i)
    
    def update_asteroids(self):
        for i in range(len(self.asteroids) - 1, -1, -1):
            asteroid = self.asteroids[i]
            
            # Move asteroid down
            asteroid["y"] += CONFIG['asteroid_speed']
            self.canvas.move(asteroid["id"], 0, CONFIG['asteroid_speed'])
            for crater in asteroid["craters"]:
                self.canvas.move(crater, 0, CONFIG['asteroid_speed'])
            
            # Remove if off screen
            if asteroid["y"] > SCREEN_HEIGHT + 20:
                self.canvas.delete(asteroid["id"])
                for crater in asteroid["craters"]:
                    self.canvas.delete(crater)
                self.asteroids.pop(i)
    
    def update_background_stars(self):
        for star in self.background_stars:
            self.canvas.move(star["id"], 0, star["speed"])
            
            # Get current position
            pos = self.canvas.coords(star["id"])
            if pos and len(pos) >= 2 and pos[1] > SCREEN_HEIGHT:
                # Reset star to top of screen
                x = random.randint(0, SCREEN_WIDTH)
                size = random.randint(1, 3)
                self.canvas.coords(star["id"], x, 0, x + size, size)
    
    def check_collisions(self):
        # Player hitbox
        player_hitbox = {
            "x": self.player_x - 25,
            "y": self.player_y - 25,
            "width": 50,
            "height": 50
        }
        
        # Check star collisions
        for star in self.stars:
            if not star["collected"]:
                star_hitbox = {
                    "x": star["x"] - 15,
                    "y": star["y"] - 15,
                    "width": 30,
                    "height": 30
                }
                
                if self.is_colliding(player_hitbox, star_hitbox):
                    star["collected"] = True
                    self.score += CONFIG['star_value']
                    self.update_hud()
                    self.play_collect_sound()
        
        # Check asteroid collisions
        for i in range(len(self.asteroids) - 1, -1, -1):
            asteroid = self.asteroids[i]
            asteroid_hitbox = {
                "x": asteroid["x"] - 20,
                "y": asteroid["y"] - 20,
                "width": 40,
                "height": 40
            }
            
            if self.is_colliding(player_hitbox, asteroid_hitbox):
                # Remove asteroid
                self.canvas.delete(asteroid["id"])
                for crater in asteroid["craters"]:
                    self.canvas.delete(crater)
                self.asteroids.pop(i)
                
                # Take damage
                self.health -= CONFIG['asteroid_damage']
                self.update_hud()
                
                # Flash player
                self.player_flash_timer = 15
                
                # Play hit sound
                self.play_hit_sound()
                
                # Check if game over
                if self.health <= 0:
                    self.game_over(False)
                    break
    
    def is_colliding(self, rect1, rect2):
        return (
            rect1["x"] < rect2["x"] + rect2["width"] and
            rect1["x"] + rect1["width"] > rect2["x"] and
            rect1["y"] < rect2["y"] + rect2["height"] and
            rect1["y"] + rect1["height"] > rect2["y"]
        )
    
    def update_hud(self):
        self.canvas.delete("hud")
        
        # Draw score and health
        score_text = f"Score: {self.score}"
        health_text = f"Health: {self.health}"
        
        # Score background
        self.canvas.create_rectangle(10, 10, 150, 40, 
                                   fill=BLACK, outline=BLUE, width=1, tags="hud")
        
        # Health background
        self.canvas.create_rectangle(10, 50, 150, 80, 
                                   fill=BLACK, outline=BLUE, width=1, tags="hud")
        
        # Score and health text
        self.canvas.create_text(80, 25, text=score_text, fill=WHITE, 
                               font=("Arial", 14), tags="hud")
        self.canvas.create_text(80, 65, text=health_text, fill=WHITE, 
                               font=("Arial", 14), tags="hud")
    
    def game_over(self, won=False):
        self.state = "game_over"
        
        # Create semi-transparent overlay
        self.canvas.create_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 
                                   fill="#000000", stipple="gray50", tags="game_over")
        
        # Show game over or victory message
        if won or self.score >= CONFIG['win_score']:
            title_text = "Victory!"
            title_color = GREEN
            message_text = f"Congratulations! You scored {self.score} points!"
        else:
            title_text = "Game Over"
            title_color = RED
            message_text = f"Your final score: {self.score}"
        
        self.canvas.create_text(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3, 
                               text=title_text, fill=title_color, 
                               font=("Arial", 48), tags="game_over")
        
        self.canvas.create_text(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 60, 
                               text=message_text, fill=WHITE, 
                               font=("Arial", 20), tags="game_over")
        
        # Draw restart button
        button_x = SCREEN_WIDTH // 2 - 100
        button_y = SCREEN_HEIGHT // 2 + 50
        button_width = 200
        button_height = 50
        
        self.canvas.create_rectangle(button_x, button_y, 
                                    button_x + button_width, button_y + button_height, 
                                    fill=BLUE, outline="#5A64FF", width=2, tags="game_over")
        
        self.canvas.create_text(SCREEN_WIDTH // 2, button_y + button_height // 2, 
                               text="Play Again", fill=WHITE, 
                               font=("Arial", 20), tags="game_over")
        
        # Make button clickable
        self.canvas.tag_bind("game_over", "<Button-1>", lambda event: self.start_game())
    
    def play_collect_sound(self):
        # We can't easily play sounds in tkinter without external libraries
        # This is just a placeholder
        pass
    
    def play_hit_sound(self):
        # We can't easily play sounds in tkinter without external libraries
        # This is just a placeholder
        pass
    
    def update(self):
        if self.state == "playing":
            # Update player position
            self.update_player_position()
            
            # Update game objects
            self.update_stars()
            self.update_asteroids()
            
            # Check for collisions
            self.check_collisions()
            
            # Spawn new objects
            current_time = time.time() * 1000
            
            if current_time - self.last_star_spawn > CONFIG['star_spawn_rate']:
                self.spawn_star()
                self.last_star_spawn = current_time
            
            if current_time - self.last_asteroid_spawn > CONFIG['asteroid_spawn_rate']:
                self.spawn_asteroid()
                self.last_asteroid_spawn = current_time
            
            # Check win condition
            if self.score >= CONFIG['win_score']:
                self.game_over(True)
        
        # Always update background stars
        self.update_background_stars()
        
        # Schedule next update
        self.root.after(16, self.update)  # ~60 FPS

# Run the game
if __name__ == "__main__":
    root = tk.Tk()
    game = SpaceExplorer(root)
    root.mainloop()