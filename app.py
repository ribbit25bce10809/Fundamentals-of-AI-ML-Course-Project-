import pygame
import heapq

# --- Configuration ---
WIDTH, HEIGHT = 600, 600
ROWS = 20
GRID_SIZE = WIDTH // ROWS

# Colors
WHITE = (255, 255, 255) # Clean Floor
BLACK = (0, 0, 0)       # Wall/Obstacle
GREY = (200, 200, 200)  # Grid lines
RED = (255, 0, 0)       # Path
GREEN = (0, 255, 0)     # Vacuum Agent
BROWN = (139, 69, 19)   # Dirt
BLUE = (0, 0, 255)      # Scanning area

class Node:
    def __init__(self, row, col):
        self.row, self.col = row, col
        self.x, self.y = row * GRID_SIZE, col * GRID_SIZE
        self.color = WHITE
        self.neighbors = []

    def get_pos(self): return self.row, self.col
    def is_wall(self): return self.color == BLACK
    def make_wall(self): self.color = BLACK
    def make_dirt(self): self.color = BROWN
    def make_agent(self): self.color = GREEN
    def make_path(self): self.color = RED

    def draw(self, win):
        pygame.draw.rect(win, self.color, (self.x, self.y, GRID_SIZE, GRID_SIZE))

# --- A* Algorithm Logic ---
def h(p1, p2):
    """Manhattan distance heuristic."""
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)

def reconstruct_path(came_from, current, draw):
    path = []
    while current in came_from:
        current = came_from[current]
        path.append(current)
        current.make_path()
        draw()
    return path

def a_star(draw, grid, start, end):
    count = 0
    open_set = []
    heapq.heappush(open_set, (0, count, start))
    came_from = {}
    
    g_score = {node: float("inf") for row in grid for node in row}
    g_score[start] = 0
    f_score = {node: float("inf") for row in grid for node in row}
    f_score[start] = h(start.get_pos(), end.get_pos())

    open_set_hash = {start}

    while open_set:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        current = heapq.heappop(open_set)[2]
        open_set_hash.remove(current)

        if current == end:
            return reconstruct_path(came_from, end, draw)

        for neighbor in get_neighbors(grid, current):
            temp_g_score = g_score[current] + 1

            if temp_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = temp_g_score
                f_score[neighbor] = temp_g_score + h(neighbor.get_pos(), end.get_pos())
                if neighbor not in open_set_hash:
                    count += 1
                    heapq.heappush(open_set, (f_score[neighbor], count, neighbor))
                    open_set_hash.add(neighbor)
        draw()
    return None

def get_neighbors(grid, node):
    neighbors = []
    r, c = node.row, node.col
    if r < ROWS - 1 and not grid[r+1][c].is_wall(): neighbors.append(grid[r+1][c])
    if r > 0 and not grid[r-1][c].is_wall(): neighbors.append(grid[r-1][c])
    if c < ROWS - 1 and not grid[r][c+1].is_wall(): neighbors.append(grid[r][c+1])
    if c > 0 and not grid[r][c-1].is_wall(): neighbors.append(grid[r][c-1])
    return neighbors

# --- Grid & UI Setup ---
def make_grid():
    return [[Node(i, j) for j in range(ROWS)] for i in range(ROWS)]

def draw_grid(win):
    for i in range(ROWS):
        pygame.draw.line(win, GREY, (0, i * GRID_SIZE), (WIDTH, i * GRID_SIZE))
        pygame.draw.line(win, GREY, (i * GRID_SIZE, 0), (i * GRID_SIZE, HEIGHT))

def draw(win, grid):
    win.fill(WHITE)
    for row in grid:
        for node in row:
            node.draw(win)
    draw_grid(win)
    pygame.display.update()

# --- Main Loop ---
def main():
    grid = make_grid()
    clock = pygame.time.Clock()
    start = None
    end = None
    run = True

    print("INSTRUCTIONS:\n1. Left Click: Set Start (Green), then End (Brown), then Walls (Black)\n2. Right Click: Reset cell\n3. Space: Run Agent")

    while run:
        clock.tick(60)
        draw(pygame.display.set_mode((WIDTH, HEIGHT)), grid)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: run = False

            if pygame.mouse.get_pressed()[0]: # Left Click
                pos = pygame.mouse.get_pos()
                row, col = pos[0] // GRID_SIZE, pos[1] // GRID_SIZE
                node = grid[row][col]
                if not start:
                    start = node
                    start.make_agent()
                elif not end:
                    end = node
                    end.make_dirt()
                elif node != end and node != start:
                    node.make_wall()

            elif pygame.mouse.get_pressed()[2]: # Right Click
                pos = pygame.mouse.get_pos()
                row, col = pos[0] // GRID_SIZE, pos[1] // GRID_SIZE
                grid[row][col].color = WHITE

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and start and end:
                    a_star(lambda: draw(pygame.display.set_mode((WIDTH, HEIGHT)), grid), grid, start, end)

    pygame.quit()

main()