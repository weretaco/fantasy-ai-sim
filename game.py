import os
import sys

from random import randrange

from pathfinding import *
from renderer import *
#from unit import *
from worldmap import *

class AIGame:
   renderer: Renderer
   screen: pygame.Surface
   font: pygame.font.Font
   world_map: WorldMap
   player: Unit
   units: list[Unit]
   structures: list[Structure]

   pathfinder: PathFinder
   path: list[Node]
   path_target: int = -1

   screen_center: tuple[int, int]
   focus: tuple[int, int]

   ENABLE_DEBUGGING: bool = False

   def __init__(self):
      self.renderer = None
      self.screen = None
      self.world_map = None
      self.player = None
      self.units = []
      self.structures = []

      self.pathfinder = None
      self.path = None

      self.screen_center = (0, 0)
      self.focus = (0, 0)

   def run(self):
      print("Welcome to the simulation!")

      self.init()
      self.main_loop()
      self.cleanup()


   # TODO: Maybe move everything in init() into the constructor   
   def init(self):
      os.environ["SDL_VIDEO_CENTERED"] = '1'

      pygame.init()

      info = pygame.display.Info()

      #SCREEN_WIDTH, SCREEN_HEIGHT = 600, 600
      SCREEN_WIDTH, SCREEN_HEIGHT = info.current_w, info.current_h

      self.screen = self.create_window(SCREEN_WIDTH, SCREEN_HEIGHT)
      self.screen_center = (self.screen.get_width() // 2, self.screen.get_height() // 2)
      print(f"width: {self.screen.get_width()}, height: {self.screen.get_height()}")

      self.font = pygame.font.SysFont('Comic Sans MS', 48)

      self.renderer = Renderer(self.screen)

      self.structures.append(Structure((400, 400), (200, 200),pygame.Color(150, 75, 34),  "Tavern", self.font))

      self.world_map = WorldMap(20, 20, 100, self.structures)

      enemyColor = pygame.Color(255, 0, 0)
      playerColor = pygame.Color(9, 9, 255)
      unitRadius = 25

      for i in range(8):
         self.place_unit_randomly(unitRadius, enemyColor, unitRadius)

      self.player = Unit((200, 200), unitRadius, playerColor)

      print("initialization successful")


   def place_unit_randomly(self, radius: int, color: pygame.Color, unitRadius: int):
      margin: int = unitRadius * 2
      position: tuple[int, int] = None

      while True:
         position = (randrange(margin, self.world_map.get_pixel_width() - margin), randrange(margin, self.world_map.get_pixel_height() - margin))

         collides: bool = False
         for s in self.structures:
            if s.collides(position, radius):
               collides = True
               break

         if not collides:
            break

      self.units.append(Unit(position, unitRadius, color))


   def create_window(self, width, height) -> pygame.Surface:
      #return pygame.display.set_mode((width, height), pygame.RESIZABLE)
      #return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
      return pygame.display.set_mode((width, height), pygame.FULLSCREEN)


   def cleanup(self):
      print("Cleaning up...")
      pygame.quit()
      print("Done cleaning up")
      sys.exit()


   def main_loop(self):
      running = True

      timeLastFrame = pygame.time.get_ticks()

      while running:

         timeThisFrame = pygame.time.get_ticks()
         time_elapsed = timeThisFrame - timeLastFrame
         timeLastFrame = timeThisFrame

         # TODO: Perhaps handle this using events instead
         keys = pygame.key.get_pressed()

         if keys[pygame.K_ESCAPE]:
            running = False

         # Process Events
         for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
               if event.key == pygame.K_b:
                  self.ENABLE_DEBUGGING = not self.ENABLE_DEBUGGING
            elif event.type == pygame.MOUSEBUTTONUP:
               mouse_pos = pygame.mouse.get_pos()

               map_pos = (
                  mouse_pos[0] - self.screen_center[0] + self.player.position[0],
                  mouse_pos[1] - self.screen_center[1] + self.player.position[1])

               self.pathfinder = self.world_map.get_pathfinder(5, self.player, self.player.position, map_pos)

               self.path = self.pathfinder.get_path_thetastar()
               self.path_target = -1

               self.player.moving = False

            elif event.type == pygame.QUIT:
               running = False

         self.update(time_elapsed)

         self.render_frame()

         pygame.display.update()


   def update(self, time_elapsed: int):
      unitRadius = 25
      margin = unitRadius * 2

      for unit in self.units:
         if not unit.moving:
            unit.set_target((randrange(margin, self.world_map.get_pixel_width() - margin), randrange(margin, self.world_map.get_pixel_height())))

      for unit in self.units:
            unit.move(time_elapsed, self.structures)

      # TODO: The logic for moving along a pre-determined path should really be handled inside the Unit class
      # TODO: Add more convenient functions for converting between map pixels and pathfinding nodes
      #  - There are currently really 3 coordinate systems: screen pixels, map tiles, and pathfinding nodes

      if not self.player.moving and self.path is not None:
         self.path_target += 1

         if self.path_target == len(self.path):
            self.path = None
            self.path_target = -1
         else:
            next_target: Node = self.path[self.path_target]

            self.player.set_target(next_target.get_world_pos(self.pathfinder.get_pixels_per_node()))

      self.player.move(time_elapsed, self.structures, True)


   def render_frame(self):
      self.screen.fill((0, 0, 0))

      self.focus = self.player.position

      self.world_map.draw(self.screen, self.focus)

      for s in self.structures:
         #s.draw(self.screen, self.focus)
         self.renderer.draw_structure(s, self.get_screen_pos(s.position))

      for u in self.units:
         self.renderer.draw_unit(u, self.get_screen_pos(u.position))

      self.renderer.draw_unit(self.player, self.get_screen_pos(self.player.position))

      if self.pathfinder is None or not self.ENABLE_DEBUGGING:
         return

      '''
      pixels_per_node: int = self.pathfinder.pixels_per_node()
      for start, end, has_los in self.pathfinder.los_check:
         color: pygame.Color = (0, 0, 255) if has_los else (255, 0, 0)

         start_pixels: tuple[int, int] = start.get_center_on_screen(screen_center, self.focus, pixels_per_node)
         end_pixels: tuple[int, int] = end.get_center_on_screen(screen_center, self.focus, pixels_per_node)

         pygame.draw.line(self.screen, color, start_pixels, end_pixels, width=5)
      '''

      # get_center_on_screen REF
      '''
      def get_center_on_screen(self, screen_center: tuple[int, int], focus: tuple[int, int], size: int) -> tuple[int, int]:
         pixels_x = self.x * size
         pixels_y = self.y * size
         half_size: int = size // 2
   
         return pixels_x + half_size + screen_center[0] - focus[0], pixels_y + half_size + screen_center[1] - focus[1]
      '''

      for i, node in enumerate(self.path or []):
         node_size: int = self.pathfinder.get_pixels_per_node()
         color: pygame.Color = pygame.Color(255, 223, 33) if self.path_target == i else pygame.Color(0, 0, 0)

         self.renderer.draw_node(self.get_screen_pos(node.get_world_pos(node_size)), node_size, color)

   def get_screen_pos(self, world_pos: tuple[int, int]) -> tuple[int, int]:
      return world_pos[0] + self.screen_center[0] - self.focus[0], world_pos[1] + self.screen_center[1] - self.focus[1]


AIGame().run()