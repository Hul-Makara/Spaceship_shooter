"""
SIMPLE STAR SHOOTER
A clean, beginner-friendly 5-level space shooter built with Pygame.

HOW TO RUN
    python simple_star_shooter.py

CONTROLS
    Left / Right (or A / D) ... Move ship
    Space .................... Shoot
    Enter .................... Start / Next level / Play again
    Esc ...................... Back to menu / Quit

PROJECT FILES
    simple_star_shooter.py ... Main game loop, collisions, menus, and HUD
    settings.py .............. Window size, colours, lives, and LEVELS config
    player.py ................ Player spaceship class
    enemies.py ............... Enemy and Boss classes
    bullet.py ................ Bullet projectile class
    powerup.py ............... Falling power-up collectibles (Shield / Double Shot)
"""
import math
import os
import random
import sys

import pygame

from enemies import Boss, Enemy
from player import Player
from powerup import PowerUp
from settings import (
    BG,
    BLUE,
    FPS,
    GRAY,
    GREEN,
    HEIGHT,
    LEVELS,
    ORANGE,
    RED,
    START_LIVES,
    WHITE,
    WIDTH,
    YELLOW,
)


class SimpleStarShooter:
    """Main game controller managing states, entities, collisions, and rendering."""

    def __init__(self):
        """Initialize Pygame, window display, starfield, and initial menu state."""
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Simple Star Shooter")
        self.clock = pygame.time.Clock()
        self.fonts = {}
        self.bg_image, self.bg_flipped = self._load_background()
        self.bg_y = 0.0
        # Background stars: [x, y, fall_speed]
        self.stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.6, 2.8)]
                      for _ in range(70)]
        self.high_score = 0
        self.state = "menu"     # One of: menu / playing / level_clear / game_over / victory
        self.reset_game()

    @staticmethod
    def _load_background():
        """Load, aspect-crop to 800x600, and prepare a seamless scrolling nebula pair."""
        bg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Image", "galaxynebula.jpeg")
        img = pygame.image.load(bg_path)
        if pygame.display.get_surface():
            img = img.convert()
        # Scale by height first, then center-crop width so spiral galaxies aren't stretched
        scaled_w = max(WIDTH, int(img.get_width() * HEIGHT / img.get_height()))
        img = pygame.transform.smoothscale(img, (scaled_w, HEIGHT))
        crop_x = (scaled_w - WIDTH) // 2
        bg = img.subsurface(pygame.Rect(crop_x, 0, WIDTH, HEIGHT)).copy()
        return bg, pygame.transform.flip(bg, False, True)

    def font(self, size):
        """Return a cached Pygame font for the given pixel size."""
        if size not in self.fonts:
            self.fonts[size] = pygame.font.SysFont(None, size)
        return self.fonts[size]

    def draw_text(self, text, size, color, center):
        """Render centered text directly onto the main screen."""
        img = self.font(size).render(text, True, color)
        self.screen.blit(img, img.get_rect(center=center))

    def reset_game(self):
        """Reset score, lives, and player ship for a fresh run from Level 1."""
        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        self.player = Player()
        self.load_level()

    def load_level(self):
        """Clear active entities and prepare timers/boss for the current level."""
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.powerups = []
        self.particles = []
        self.kills = 0
        self.spawn_timer = 50
        self.banner_timer = 90
        self.boss = Boss() if LEVELS[self.level]["boss"] else None
        self.player.rect.midbottom = (WIDTH // 2, HEIGHT - 28)
        self.player.invincible = 60

    def spawn_explosion(self, x, y, color, count=12):
        """Create a burst of radial explosion particles at (x, y)."""
        for _ in range(count):
            ang = random.uniform(0, 2 * math.pi)
            spd = random.uniform(1, 3.5)
            # Each particle stores: [x, y, vx, vy, frames_left, color]
            self.particles.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd, random.randint(14, 24), color])

    def damage_player(self):
        """Apply a hit to the player, absorbing it with Shield if active."""
        p = self.player
        if p.invincible > 0:
            return
        if p.shield > 0:
            p.shield = 0
            p.invincible = 40
            return
        self.lives -= 1
        p.invincible = 120      # Grant 2 seconds of post-hit invincibility
        self.spawn_explosion(p.rect.centerx, p.rect.centery, ORANGE, 20)
        if self.lives <= 0:
            self.high_score = max(self.high_score, self.score)
            self.state = "game_over"

    def handle_key(self, key):
        """Handle single-press menu and navigation keys."""
        if key == pygame.K_ESCAPE:
            if self.state == "menu":
                pygame.quit()
                sys.exit()
            self.high_score = max(self.high_score, self.score)
            self.state = "menu"
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.state == "menu":
                self.reset_game()
                self.state = "playing"
            elif self.state == "level_clear":
                self.level += 1
                self.load_level()
                self.state = "playing"
            elif self.state in ("game_over", "victory"):
                self.state = "menu"

    def update(self, keys):
        """Advance background stars and run gameplay logic when playing."""
        # Slowly scroll the galaxy background seamlessly across a 2-screen loop
        self.bg_y = (self.bg_y + 0.5) % (HEIGHT * 2)

        # Scroll background stars continuously on all screens
        for s in self.stars:
            s[1] += s[2]
            if s[1] > HEIGHT:
                s[0], s[1] = random.randint(0, WIDTH), 0

        if self.state != "playing":
            return

        cfg = LEVELS[self.level]
        p = self.player
        p.update(keys)
        if keys[pygame.K_SPACE]:
            p.shoot(self.player_bullets)
        if self.banner_timer > 0:
            self.banner_timer -= 1

        # Spawn new enemies on schedule
        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.enemies.append(Enemy(cfg["speed"], cfg["zigzag"], cfg["shoot"]))
            self.spawn_timer = cfg["delay"]

        # Update all active game objects and remove offscreen ones
        for e in self.enemies:
            e.update(self.enemy_bullets)
        self.enemies = [e for e in self.enemies if e.rect.top <= HEIGHT]

        if self.boss:
            self.boss.update(self.enemy_bullets)

        for b in self.player_bullets + self.enemy_bullets:
            b.update()
        self.player_bullets = [b for b in self.player_bullets if not b.offscreen()]
        self.enemy_bullets = [b for b in self.enemy_bullets if not b.offscreen()]

        for pu in self.powerups:
            pu.update()
        self.powerups = [pu for pu in self.powerups if pu.rect.top <= HEIGHT]

        for pt in self.particles:
            pt[0] += pt[2]
            pt[1] += pt[3]
            pt[4] -= 1
        self.particles = [pt for pt in self.particles if pt[4] > 0]

        # Check collisions: player bullets against enemies and the boss
        for b in self.player_bullets[:]:
            hit = False
            for e in self.enemies[:]:
                if b.rect.colliderect(e.rect):
                    self.enemies.remove(e)
                    self.score += 10
                    self.kills += 1
                    self.spawn_explosion(e.rect.centerx, e.rect.centery, e.color)
                    # 28% chance for a defeated enemy to drop a power-up
                    if random.random() < 0.28:
                        self.powerups.append(PowerUp(e.rect.centerx, e.rect.centery, random.choice(["shield", "double"])))
                    hit = True
                    break
            if not hit and self.boss and b.rect.colliderect(self.boss.rect):
                self.boss.hp -= 1
                self.score += 5
                self.spawn_explosion(b.rect.centerx, b.rect.top, YELLOW, 4)
                hit = True
            if hit:
                self.player_bullets.remove(b)

        # Check collisions: enemy bullets and enemy ships against the player
        for b in self.enemy_bullets[:]:
            if b.rect.colliderect(p.rect):
                self.enemy_bullets.remove(b)
                self.damage_player()
        for e in self.enemies[:]:
            if e.rect.colliderect(p.rect):
                self.enemies.remove(e)
                self.spawn_explosion(e.rect.centerx, e.rect.centery, e.color)
                self.damage_player()

        if self.state != "playing":
            return

        # Collect power-ups touched by the player
        for pu in self.powerups[:]:
            if pu.rect.colliderect(p.rect):
                self.powerups.remove(pu)
                if pu.kind == "shield":
                    p.shield = 600
                else:
                    p.double_shot = 600
                self.score += 20

        # Check level completion or final boss victory
        if cfg["boss"]:
            if self.boss and self.boss.hp <= 0:
                self.spawn_explosion(self.boss.rect.centerx, self.boss.rect.centery, ORANGE, 50)
                self.score += 500
                self.high_score = max(self.high_score, self.score)
                self.boss = None
                self.state = "victory"
        elif self.kills >= cfg["kills"]:
            self.score += 50 * self.level
            self.high_score = max(self.high_score, self.score)
            self.state = "level_clear"

    def draw(self):
        """Render background stars and the active screen (menu, gameplay, or end screen)."""
        # Draw two alternating (normal + mirrored) background tiles for seamless scrolling
        y = int(self.bg_y)
        self.screen.blit(self.bg_image, (0, y))
        self.screen.blit(self.bg_flipped, (0, y - HEIGHT))
        self.screen.blit(self.bg_image, (0, y - HEIGHT * 2))

        for x, y, spd in self.stars:
            c = int(80 + spd * 55)
            pygame.draw.circle(self.screen, (c, c, c), (int(x), int(y)), 1 if spd < 2 else 2)

        cx = WIDTH // 2
        if self.state == "menu":
            self.draw_text("SIMPLE STAR SHOOTER", 72, BLUE, (cx, 150))
            self.draw_text("5 Levels • Easy to Play & Customize", 30, WHITE, (cx, 215))
            self.draw_text("Move: Left/Right or A/D    Shoot: Space", 26, GRAY, (cx, 295))
            self.draw_text("Power-ups: S = Shield    D = Double Shot", 26, GRAY, (cx, 330))
            self.draw_text("Press ENTER to Start", 40, YELLOW, (cx, 420))
            if self.high_score:
                self.draw_text(f"High Score: {self.high_score}", 28, GREEN, (cx, 485))

        elif self.state == "playing":
            for e in self.enemies:
                e.draw(self.screen)
            if self.boss:
                self.boss.draw(self.screen)
            for pu in self.powerups:
                pu.draw(self.screen, self.font(20))
            for b in self.player_bullets + self.enemy_bullets:
                b.draw(self.screen)
            self.player.draw(self.screen)
            for x, y, _, _, life, color in self.particles:
                pygame.draw.circle(self.screen, color, (int(x), int(y)), 2 if life > 8 else 1)

            # HUD: Score, remaining lives icons, and level progress / boss HP bar
            cfg = LEVELS[self.level]
            self.draw_text(f"Score: {self.score}", 28, WHITE, (75, 22))
            for i in range(self.lives):
                lx = WIDTH - 28 - i * 26
                pygame.draw.polygon(self.screen, RED, [(lx, 12), (lx - 9, 30), (lx + 9, 30)])

            if cfg["boss"] and self.boss:
                self.draw_text("LEVEL 5 - BOSS", 28, ORANGE, (cx, 18))
                pygame.draw.rect(self.screen, GRAY, (cx - 120, 34, 240, 12), 2)
                fill = int(236 * max(0, self.boss.hp) / self.boss.max_hp)
                pygame.draw.rect(self.screen, RED, (cx - 118, 36, fill, 8))
            else:
                self.draw_text(f"LEVEL {self.level}   Kills: {self.kills}/{cfg['kills']}", 28, WHITE, (cx, 22))

            if self.banner_timer > 0:
                self.draw_text(f"LEVEL {self.level}", 74, WHITE, (cx, 240))
                self.draw_text(cfg["name"], 40, YELLOW, (cx, 295))

        elif self.state == "level_clear":
            self.draw_text(f"LEVEL {self.level} CLEAR!", 68, GREEN, (cx, 210))
            self.draw_text(f"Score: {self.score}", 38, WHITE, (cx, 290))
            self.draw_text(f"Next: Level {self.level + 1} - {LEVELS[self.level + 1]['name']}", 30, ORANGE, (cx, 355))
            self.draw_text("Press ENTER to Continue", 36, YELLOW, (cx, 440))

        elif self.state == "game_over":
            self.draw_text("GAME OVER", 84, RED, (cx, 210))
            self.draw_text(f"Score: {self.score}", 40, WHITE, (cx, 295))
            self.draw_text(f"High Score: {self.high_score}", 30, GREEN, (cx, 345))
            self.draw_text("Press ENTER for Menu", 34, YELLOW, (cx, 435))

        elif self.state == "victory":
            self.draw_text("VICTORY!", 90, YELLOW, (cx, 200))
            self.draw_text("You defeated the Mothership Boss!", 34, WHITE, (cx, 280))
            self.draw_text(f"Final Score: {self.score}", 44, GREEN, (cx, 345))
            self.draw_text("Press ENTER for Menu", 34, YELLOW, (cx, 435))

    def run(self):
        """Run the main 60 FPS game loop."""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
            self.update(pygame.key.get_pressed())
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    SimpleStarShooter().run()
