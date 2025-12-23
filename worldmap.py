#from pathfinding import *
#from structure import *
from unit import *

class WorldMap:
   width: int
   height: int
   tile_size: int
   structures: list[Structure]

   def __init__(self, width: int, height: int, tile_size: int, structures: list[Structure]):
      self.width = width
      self.height = height
      self.tile_size = tile_size
      self.structures = structures


   def get_pixel_width(self) -> int:
      return self.width * self.tile_size


   def get_pixel_height(self) -> int:
      return self.height * self.tile_size


   def draw(self, screen: pygame.Surface, focus: tuple[int, int]):
      center = (screen.get_width() // 2, screen.get_height() // 2)

      half_tile_size = self.tile_size // 2
      start = (center[0] - focus[0] + half_tile_size, center[1] - focus[1] + half_tile_size)

      for i in range(self.width):
         for j in range(self.height):
            self.__draw_tile(screen, (start[0] + i * self.tile_size, start[1] + j * self.tile_size))


   def get_pathfinder(self, nodes_per_tile: int, unit: Unit, start_pos: tuple[int,int], end_pos: tuple[int,int]) -> 'PathFinder':
      return PathFinder(self, nodes_per_tile, unit, start_pos, end_pos)


   def __draw_tile(self, screen: pygame.Surface, center: tuple[int, int]):
      start = self.tile_size // 2
      tile_rect = pygame.Rect((center[0] - start, center[1] - start), (self.tile_size, self.tile_size))

      pygame.draw.rect(screen, (34, 139, 34), tile_rect)
      pygame.draw.rect(screen, (60, 65, 66), tile_rect, 2)

# importing at end to get recursive imports working
from pathfinding import *