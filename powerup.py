"""Collectible power-ups dropped by defeated enemies."""
import pygame

from settings import BG, GREEN, WHITE, YELLOW


class PowerUp:
    """Falling power-up box: 'shield' (S) or 'double' (D)."""

    def __init__(self, x, y, kind):
        """Spawn a power-up centered at (x, y) of type 'shield' or 'double'."""
        self.rect = pygame.Rect(0, 0, 26, 26)
        self.rect.center = (x, y)
        # Use float y so slow fractional fall speed (1.5 px/frame) accumulates smoothly
        self.y = float(self.rect.y)
        self.kind = kind

    def update(self):
        """Move the power-up downward each frame."""
        self.y += 1.5
        self.rect.y = int(self.y)

    def draw(self, surf, font):
        """Draw the coloured power-up box with its icon letter."""
        color = GREEN if self.kind == "shield" else YELLOW
        pygame.draw.rect(surf, color, self.rect, border_radius=5)
        pygame.draw.rect(surf, WHITE, self.rect, 2, border_radius=5)
        label = font.render("S" if self.kind == "shield" else "D", True, BG)
        surf.blit(label, label.get_rect(center=self.rect.center))
