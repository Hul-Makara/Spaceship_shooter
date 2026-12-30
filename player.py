"""Player spaceship movement, shooting, power-up timers, and pixel-art sprite rendering."""
import os

import pygame

from bullet import Bullet
from settings import BLUE, GREEN, HEIGHT, WIDTH, YELLOW

# Path to the player's pixel-art image and its on-screen display height
PLAYER_IMAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Image", "Allies.png")
PLAYER_HEIGHT = 68


class Player:
    """Controls the player's starfighter, weapons, and temporary power-ups."""

    def __init__(self):
        """Load the ship sprite and initialize player position and timers."""
        self.image = self._load_sprite()
        self.rect = self.image.get_rect()
        self.rect.midbottom = (WIDTH // 2, HEIGHT - 28)
        self.speed = 7
        self.cooldown = 0       # Frames remaining before the next shot
        self.invincible = 0     # Frames of post-hit blink protection
        self.shield = 0         # Frames remaining for the Shield power-up
        self.double_shot = 0    # Frames remaining for Double Shot

    @staticmethod
    def _load_sprite():
        """Load, crop transparent margins, and scale the player sprite."""
        img = pygame.image.load(PLAYER_IMAGE_PATH)
        if pygame.display.get_surface():
            img = img.convert_alpha()
        # Trim transparent outer margin so the sprite and hitbox fit tightly
        crop_rect = img.get_bounding_rect(20)
        if crop_rect.width > 0 and crop_rect.height > 0:
            img = img.subsurface(crop_rect)
        scaled_width = max(1, int(img.get_width() * PLAYER_HEIGHT / img.get_height()))
        return pygame.transform.smoothscale(img, (scaled_width, PLAYER_HEIGHT))

    def update(self, keys):
        """Handle horizontal movement and count down active timers."""
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        # Keep the ship inside the game window
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        self.cooldown = max(0, self.cooldown - 1)
        self.invincible = max(0, self.invincible - 1)
        self.shield = max(0, self.shield - 1)
        self.double_shot = max(0, self.double_shot - 1)

    def shoot(self, bullets):
        """Fire one blue bullet (or two yellow bullets if Double Shot is active)."""
        if self.cooldown > 0:
            return
        if self.double_shot > 0:
            bullets.append(Bullet(self.rect.left + 12, self.rect.top + 8, 0, -12, YELLOW))
            bullets.append(Bullet(self.rect.right - 12, self.rect.top + 8, 0, -12, YELLOW))
        else:
            bullets.append(Bullet(self.rect.centerx, self.rect.top, 0, -12, BLUE))
        self.cooldown = 10

    def draw(self, surf):
        """Draw the player sprite (blinking when invincible) and active shield ring."""
        if self.invincible > 0 and (self.invincible // 5) % 2 == 0:
            return
        surf.blit(self.image, self.rect)
        if self.shield > 0:
            radius = max(self.rect.width, self.rect.height) // 2 + 6
            pygame.draw.circle(surf, GREEN, self.rect.center, radius, 2)
