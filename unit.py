import math

from structure import *

class Unit:
   position: tuple[int, int]
   radius: int
   color: pygame.Color
   target: tuple[int, int]
   moving: bool

   real_pos: tuple[float, float]


   def __init__(self, position: tuple[int, int], radius: int, color: pygame.Color):
      self.position = position
      self.radius = radius
      self.color = color
      self.target = position
      self.moving = False
      self.real_pos = (float(position[0]), float(position[1]))


   def set_target(self, target: tuple[int, int]):
      self.target = target
      self.moving = True


   # if pathfinding was used for this unit, don't bother checking collisions here
   def move(self, time_elapsed: int, structures: list[Structure], pathfinding_used: bool = False):
      if not self.moving:
         return

      speed: float = 200.0
      dist: float = time_elapsed * speed / 1000.0

      real_target = (float(self.target[0]), float(self.target[1]))

      remaining_dist: float = math.hypot(real_target[0] - self.real_pos[0], real_target[1] - self.real_pos[1])

      if remaining_dist <= dist:
         self.real_pos = real_target
         self.moving = False
      else:
         self.real_pos = (self.real_pos[0] + ((real_target[0] - self.real_pos[0]) / remaining_dist * dist),
                          self.real_pos[1] + ((real_target[1] - self.real_pos[1]) / remaining_dist * dist))

      prev_pos = self.position

      self.position = (int(self.real_pos[0]), int(self.real_pos[1]))

      if not pathfinding_used:
         for s in structures:
            if s.collides(self.position, self.radius):
               self.position = prev_pos
               self.real_pos = (float(prev_pos[0]), float(prev_pos[1]))
               break