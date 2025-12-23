import pygame

from structure import *
from unit import *

class Renderer:
   screen: pygame.Surface
   #font: pygame.font.Font

   screen_center: tuple[int, int]

   # TODO: Decide if I want to have a draw_map function here


   def __init__(self, screen: pygame.Surface):
      self.screen = screen
      self.screen_center = (screen.get_width() // 2, screen.get_height() // 2)

      self.font = (0, 0)


   # Unused
   def draw_unit(self, unit: Unit, center: tuple[int, int]):
      pygame.draw.circle(self.screen, unit.color, center, float(unit.radius))


   # Unused
   def draw_structure(self, structure: Structure, center: tuple[int, int]):
      width: int = structure.size[0]
      height: int = structure.size[1]

      tile_rect: pygame.rect.Rect = pygame.Rect((center[0] - width / 2, center[1] - height / 2), structure.size)

      text_pos: tuple[int, int] = (center[0] - (structure.text_surface.get_width() // 2), center[1] - (structure.text_surface.get_height() // 2))

      pygame.draw.rect(self.screen, structure.color, tile_rect)
      self.screen.blit(structure.text_surface, text_pos)


   def draw_node(self, center: tuple[int, int], size: int, color: pygame.Color):
      half_size: int = size // 2
      top_left: tuple[float, float] = (float(center[0] - half_size), float(center[1] - half_size))
      pygame.draw.rect(self.screen, color, pygame.Rect(top_left, (size, size)))