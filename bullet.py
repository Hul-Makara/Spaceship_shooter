"""Bullet projectile used by the player, enemies, and boss."""
import pygame

from settings import HEIGHT, WIDTH


class Bullet:
    """Represents a single laser bolt moving at a constant velocity."""

    def __init__(self, x, y, vx, vy, color):
        """Create a bullet centered at (x, y) with velocity (vx, vy) and colour."""
        self.rect = pygame.Rect(0, 0, 6, 14)
        self.rect.center = (x, y)
        # Store exact float positions so diagonal/fractional speeds stay smooth
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.color = color

    def update(self):
        """Advance the bullet by one frame."""
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (int(self.x), int(self.y))

    def offscreen(self):
        """Return True once the bullet has completely left the screen."""
        return self.rect.bottom < 0 or self.rect.top > HEIGHT or self.rect.right < 0 or self.rect.left > WIDTH

    def draw(self, surf):
        """Draw the bullet as a rounded rectangle."""
        pygame.draw.rect(surf, self.color, self.rect, border_radius=3)
