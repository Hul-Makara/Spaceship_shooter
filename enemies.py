"""Regular enemies and the Level 5 Mothership Boss using the pixel-art sprite."""
import math
import os
import random

import pygame

from bullet import Bullet
from settings import GREEN, ORANGE, PURPLE, RED, WIDTH

# Path to the enemy pixel-art image and display heights for normal enemies vs. Boss
ENEMY_IMAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Image", "Enemies.png")
ENEMY_HEIGHT = 48
BOSS_HEIGHT = 120

# Cache scaled sprites so the PNG is only loaded from disk once per size
_SPRITE_CACHE = {}


def _get_enemy_sprite(target_height):
    """Load, crop, scale, and cache the enemy pixel-art sprite by target height."""
    has_display = bool(pygame.display.get_surface())
    cache_key = (target_height, has_display)
    if cache_key not in _SPRITE_CACHE:
        img = pygame.image.load(ENEMY_IMAGE_PATH)
        if has_display:
            img = img.convert_alpha()
        # Trim transparent outer padding so the hitbox matches visible ship bounds
        crop_rect = img.get_bounding_rect(20)
        if crop_rect.width > 0 and crop_rect.height > 0:
            img = img.subsurface(crop_rect)
        scaled_width = max(1, int(img.get_width() * target_height / img.get_height()))
        _SPRITE_CACHE[cache_key] = pygame.transform.smoothscale(img, (scaled_width, target_height))
    return _SPRITE_CACHE[cache_key]


class Enemy:
    """Standard enemy ship that descends and optionally zigzags or shoots."""

    def __init__(self, speed, zigzag, can_shoot):
        """Spawn an enemy just above the top edge with random horizontal placement."""
        self.image = _get_enemy_sprite(ENEMY_HEIGHT)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(60, WIDTH - self.rect.width - 60)
        self.rect.y = -self.rect.height
        self.y = float(self.rect.y)
        self.base_x = self.rect.x
        self.speed = speed
        self.zigzag = zigzag
        self.can_shoot = can_shoot
        self.wave = random.uniform(0, 6.28)          # Random starting phase for sine wave
        self.shoot_timer = random.randint(80, 160)
        # Explosion particle colour indicates enemy type
        self.color = PURPLE if zigzag else (RED if can_shoot else GREEN)

    def update(self, enemy_bullets):
        """Move downward, apply zigzag wave if enabled, and fire when ready."""
        self.y += self.speed
        self.rect.y = int(self.y)
        if self.zigzag:
            self.wave += 0.05
            x = self.base_x + math.sin(self.wave) * 55
            self.rect.x = int(max(0, min(WIDTH - self.rect.w, x)))
        if self.can_shoot and self.rect.y > 0:
            self.shoot_timer -= 1
            if self.shoot_timer <= 0:
                enemy_bullets.append(Bullet(self.rect.centerx, self.rect.bottom, 0, 3.5, RED))
                self.shoot_timer = random.randint(110, 200)

    def draw(self, surf):
        """Render the enemy sprite."""
        surf.blit(self.image, self.rect)


class Boss:
    """Level 5 Mothership Boss with 20 HP and an enraged phase at <= 50% health."""

    def __init__(self):
        """Spawn the boss centered above the screen so it can fly into view."""
        self.image = _get_enemy_sprite(BOSS_HEIGHT)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.y = -self.rect.height
        self.max_hp = 20
        self.hp = self.max_hp
        self.dir = 1                # 1 = moving right, -1 = moving left
        self.shoot_timer = 90

    def update(self, enemy_bullets):
        """Enter the arena, patrol horizontally, and fire 3-way spread shots."""
        # Fly downward into position below the HUD health bar before patrolling
        if self.rect.y < 55:
            self.rect.y += 2
            return

        # Move faster and fire more often once health drops to half or below
        speed = 3 if self.hp <= self.max_hp // 2 else 2
        self.rect.x += speed * self.dir
        if self.rect.left <= 10 or self.rect.right >= WIDTH - 10:
            self.dir *= -1

        self.shoot_timer -= 1
        if self.shoot_timer <= 0:
            self.shoot_timer = 70 if self.hp <= self.max_hp // 2 else 95
            for vx in (-1.2, 0, 1.2):
                enemy_bullets.append(Bullet(self.rect.centerx, self.rect.bottom, vx, 3.5, ORANGE))

    def draw(self, surf):
        """Draw the boss sprite and a red warning ring when enraged."""
        surf.blit(self.image, self.rect)
        if self.hp <= self.max_hp // 2:
            pygame.draw.circle(surf, RED, self.rect.center, self.rect.width // 2 + 4, 2)
