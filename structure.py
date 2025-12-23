import pygame

class Structure:
   position: tuple[int, int]
   size: tuple[int, int]
   color: pygame.Color
   text_surface: pygame.Surface


   def __init__(self, position: tuple[int, int], size: tuple[int, int], color: pygame.Color, name: str, font: pygame.font.Font):
      self.position = position
      self.size = size
      self.color = color
      self.text_surface = font.render(name, False, (0, 0, 0))
   
   def collides(self, center: tuple[int, int], radius: int) -> bool:
      half_size_x = self.size[0] // 2
      half_size_y = self.size[1] // 2

      if center[0] + radius < self.position[0] - half_size_x:
         #print('Fail #1 {0} and {1}'.format(center[0] + radius, self.position[0] - halfSizeX))
         return False
      if self.position[0] + half_size_x < center[0] - radius:
         #print('Fail #2 {0} and {1}'.format(self.position[0] + halfSizeX, center[0] - radius))
         return False
      
      if center[1] + radius < self.position[1] - half_size_y:
         #print('Fail #3 {0} and {1}'.format(center[1] + radius, self.position[1] - halfSizeY))
         return False
      if self.position[1] + half_size_y < center[1] - radius:
         #print('Fail #4 {0} and {1}'.format(self.position[1] + halfSizeY, center[1] - radius))
         return False

      #print('Success {0} {1} {2} {3} {4}'.format(self.position, halfSizeX, halfSizeY, center, radius))

      return True