from heapq import *

from unit import *

class Node:
   x: int
   y: int


   def __init__(self, x: int, y: int):
      self.x = x
      self.y = y


   # needed for sorting in heapq
   def __lt__(self, other: 'Node'):
      return self.y < other.y if self.x == other.x else self.x < other.x


   # needed for value comparison in dicts
   def __eq__(self, other):
      return isinstance(other, type(self)) and (self.x, self.y) == (other.x, other.y)


   # needed for value comparison in dicts
   def __hash__(self):
      return hash((self.x, self.y))


   # for easier debugging
   def __str__(self):
      return '({0}, {1})'.format(self.x, self.y)


   def __repr__(self):
      return self.__str__()


   def dist(self, other: 'Node') -> float:
      return pygame.Vector2(self.x, self.y).distance_to(pygame.Vector2(other.x, other.y))


   def get_world_pos(self, size: int) -> tuple[int, int]:
      pixels_x = self.x * size
      pixels_y = self.y * size
      half_size: int = size // 2

      return pixels_x + half_size, pixels_y + half_size
      

class PathFinder:
   world_map: 'WorldMap'
   width: int
   height: int
   nodes_per_tile: int
   unit: Unit

   start_node: Node
   end_node: Node

   parent: dict[Node,Node]

   los_check: list[tuple[Node,Node,bool]]


   def __init__(self, world_map: 'WorldMap', nodes_per_tile: int, unit: Unit, start_pos: tuple[int,int], end_pos: tuple[int,int]):
      self.world_map = world_map
      self.width = world_map.width * nodes_per_tile
      self.height = world_map.height * nodes_per_tile
      self.nodes_per_tile = nodes_per_tile
      self.unit = unit

      self.start_node = self.get_node_from_pos(start_pos)
      self.end_node = self.get_node_from_pos(end_pos)

      self.parent = None

      self.los_check = []


   def get_pixels_per_node(self) -> int:
      return self.world_map.tile_size // self.nodes_per_tile


   # TODO: Move these two into Node, and pass pixels_per_node as a parameter,
   # since Pathfinder gets it from WorldMap anyway

   def get_node_from_pos(self, pos: tuple[int, int]) -> Node:
      pixels_per_node: int = self.get_pixels_per_node()

      return Node(pos[0] // pixels_per_node, pos[1] // pixels_per_node)


   def get_path_astar(self) -> list[Node]:
      open: list[tuple[float, Node]] = []
      closed: list[Node] = []

      self.parent = {
         self.start_node: self.start_node
      }

      g_score: dict[Node,float] = {
         self.start_node: 0
      }

      print('Trying to find path from {0} to {1}'.format(self.start_node, self.end_node))

      heappush(open, (
         g_score[self.start_node] + self.h_euclidian(self.start_node, self.end_node),
         self.start_node
      ))

      while open:
         _, current = heappop(open)

         if current == self.end_node:
            return self.reconstruct_path(current)

         closed.append(current)

         neighbors: list[Node] = self.neighbors(current)

         dist_to_neighbor: float = 1

         n: Node
         for n in neighbors:
            # since the Euclidian distance heuristic is consistent, the first calculated g_score for a node
            # will always be the smallest

            if n not in g_score:
                  self.parent[n] = current
                  g_score[n] = g_score[current] + dist_to_neighbor
                  heappush(open, (
                     g_score[n] + self.h_euclidian(n, self.end_node),
                     n
                  ))

      return None


   def get_path_thetastar(self) -> list[Node]:
      print('Trying to find path from {0} to {1}'.format(self.start_node, self.end_node))

      if not self.is_traversable(self.end_node):
         return None

      open: list[tuple[float, Node]] = []
      open_dict: dict[Node, tuple[float, Node]] = {}
      closed: list[Node] = []

      self.parent = {
         self.start_node: self.start_node
      }

      g_score: dict[Node,float] = {
         self.start_node: 0
      }

      self.open_push(open, open_dict,
         self.start_node,
         g_score[self.start_node] + self.h_euclidian(self.start_node, self.end_node)
      )

      while open:
         _, current = self.open_pop(open, open_dict)

         if current == self.end_node:
            print('Found the goal !!!')
            return self.reconstruct_path(current)

         closed.append(current)

         neighbors: list[Node] = self.neighbors(current)

         n: Node
         for n in neighbors:
            if n not in closed:
               # update_vertex
               
               parent_n: Node = current

               has_los: bool = self.line_of_sight(self.parent[current], n)

               self.los_check.append((self.parent[current], n, has_los))

               if has_los:
                  parent_n = self.parent[current]

               if n not in g_score or (g_score[parent_n] + self.h_euclidian(parent_n, n)) < g_score[n]:
                  g_score[n] = g_score[parent_n] + self.h_euclidian(parent_n, n)
                  self.parent[n] = parent_n

                  self.open_push(open, open_dict,
                     n,
                     g_score[n] + self.h_euclidian(n, self.end_node)
                  )

      return None


   # THe two functions below are used for Theta*, and effectively allow removal
   # of tuples not at the head of the heapq in constant time
   # They aren't used for A* because the A* algorithm with an appropriate heuristic
   # guarantees that the first time a node is added to the open heap, it already
   # has the lowest cost, so it will never need to be updated
   
   # Implement heap removal like this:
   # Basically, have a list of deleted (score, node) pairs
   # when I pop from the open heap, if the popped pair is in the deleted list,
   # ignore it and pop again
   #
   # To achieve this, I could also have a dict from Node to (score, Node) pair
   # which holds all the pairs in open(). If I pop a pair, and the Node is not
   # in the map at all (which I don't think should ever happen) or the pair is
   # not the one I popped, I discard it and pop again

   def open_push(self, open: list[tuple[float, Node]], open_dict: dict[Node, tuple[float, Node]], node: Node, cost: float):
      node_cost: tuple[float, Node] = (cost, node)
      
      heappush(open, node_cost)
      open_dict[node] = node_cost


   def open_pop(self, open: list[tuple[float, Node]], open_dict: dict[Node, tuple[float, Node]]) -> tuple[float, Node]:
      node: Node = None
      cost: float = 0.0

      while node not in open_dict or open_dict[node][0] != cost:
         cost, node = heappop(open)

      del open_dict[node]

      return cost, node


   # using Bresenham's algorithm
   def line_of_sight(self, start: Node, end: Node) -> bool:
      x1: int; y1: int
      x1, y1 = start.x, start.y

      x2: int; y2: int
      x2, y2 = end.x, end.y

      dx: int = x2 - x1
      dy: int = y2 - y1

      is_steep: bool = abs(dy) > abs(dx)

      if is_steep:
         x1, y1, = y1, x1
         x2, y2 = y2, x2

      if x1 > x2:
         x1, x2 = x2, x1
         y1, y2 = y2, y1

      dx = x2 - x1
      dy = y2 - y1

      error: int = dx // 2
      y_step: int = 1 if y1 < y2 else -1
      
      y: int = y1
      for x in range(x1, x2 + 1):
         point = Node(y, x) if is_steep else Node(x, y)

         if not self.is_traversable(point):
            return False

         error -= abs(dy)
         if error < 0:
            y += y_step
            error += dx

      return True


   def h_euclidian(self, start: Node, end: Node) -> float:
      return start.dist(end)


   def neighbors(self, n: 'Node') -> list['Node']:
      nodes: list[Node] = []

      if n.x > 0:
         nodes.append(Node(n.x - 1, n.y))
      if n.x < self.width - 1:
         nodes.append(Node(n.x + 1, n.y))
      if n.y > 0:
         nodes.append(Node(n.x, n.y - 1))
      if n.y < self.height - 1:
         nodes.append(Node(n.x, n.y + 1))

      return [n for n in nodes if self.is_traversable(n)]


   def is_traversable(self, node: Node) -> bool:
      node_center: tuple[int, int] = node.get_world_pos(self.get_pixels_per_node())

      for s in self.world_map.structures:
         if s.collides(node_center, self.unit.radius):
            return False
      
      return True


   def reconstruct_path(self, end: Node) -> list[Node]:
      n: Node = end
      path: list[Node] = [ n ]

      while n != self.parent[n]:
         n = self.parent[n]
         path.append(n)

      # reverse the list
      return path[::-1]

# importing at end to get recursive imports working
from worldmap import *