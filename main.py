import pygame
import sys
import heapq
import time

pygame.init()


WIDTH = 1200
HEIGHT = 750
GRID_SIZE = 750
ROWS = 25
CELL_SIZE = GRID_SIZE // ROWS

WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,80,80)
BLUE = (0,0,255)
ORANGE = (255,165,0)
GREY = (220,220,220)
DARK = (40,40,40)
ACTIVE = (70,130,180) 

# Algorithm Colors
ASTAR_COLOR = (0,200,0)
BFS_COLOR = (0,0,200)
DIJKSTRA_COLOR = (200,0,200)
DFS_COLOR = (255,140,0)
BESTFS_COLOR = (0,180,180)

win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Disaster Evacuation System")

font = pygame.font.SysFont("Arial", 18)
big_font = pygame.font.SysFont("Arial", 22, bold=True)


class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.color = WHITE
        self.neighbors = []
        self.weight = 1

    def is_barrier(self): return self.color == BLACK
    def make_start(self): self.color = ORANGE
    def make_end(self): self.color = BLUE
    def make_barrier(self): self.color = BLACK

    def make_danger(self):
        self.color = RED
        self.weight = 20

    def make_path(self, color): self.color = color

    def reset(self):
        self.color = WHITE
        self.weight = 1

    def draw(self):
        pygame.draw.rect(win, self.color,
            (self.col*CELL_SIZE, self.row*CELL_SIZE, CELL_SIZE, CELL_SIZE))

def make_grid():
    return [[Node(i,j) for j in range(ROWS)] for i in range(ROWS)]

def draw_grid(grid):
    for row in grid:
        for node in row:
            node.draw()
    for i in range(ROWS):
        pygame.draw.line(win, GREY, (0,i*CELL_SIZE),(GRID_SIZE,i*CELL_SIZE))
        pygame.draw.line(win, GREY, (i*CELL_SIZE,0),(i*CELL_SIZE,GRID_SIZE))

class Button:
    def __init__(self, x,y,w,h,text):
        self.rect = pygame.Rect(x,y,w,h)
        self.text = text

    def draw(self, active=False):
        color = ACTIVE if active else DARK
        pygame.draw.rect(win, color, self.rect, border_radius=10)
        txt = font.render(self.text, True, WHITE)
        win.blit(txt, (self.rect.x+20, self.rect.y+12))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

def h(a,b): return abs(a.row-b.row)+abs(a.col-b.col)

def clear_paths(grid):
    for row in grid:
        for n in row:
            if n.color not in [WHITE, BLACK, RED, ORANGE, BLUE]:
                n.reset()

def reconstruct(came, current, color):
    while current in came:
        current = came[current]
        current.make_path(color)

def astar(grid, start, end):
    t0=time.time()
    count=0
    pq=[(0,count,start)]
    came={}
    g={n:float("inf") for row in grid for n in row}
    g[start]=0

    while pq:
        current=heapq.heappop(pq)[2]
        if current==end:
            reconstruct(came,end,ASTAR_COLOR)
            return time.time()-t0

        for n in current.neighbors:
            temp=g[current]+n.weight
            if temp<g[n]:
                came[n]=current
                g[n]=temp
                count+=1
                heapq.heappush(pq,(temp+h(n,end),count,n))
    return 0

def bfs(grid,start,end):
    t0=time.time()
    q=[start]; came={}; vis={start}
    while q:
        cur=q.pop(0)
        if cur==end:
            reconstruct(came,end,BFS_COLOR)
            return time.time()-t0
        for n in cur.neighbors:
            if n not in vis:
                vis.add(n); came[n]=cur; q.append(n)
    return 0

def dfs(grid,start,end):
    t0=time.time()
    stack=[start]; came={}; vis={start}
    while stack:
        cur=stack.pop()
        if cur==end:
            reconstruct(came,end,DFS_COLOR)
            return time.time()-t0
        for n in cur.neighbors:
            if n not in vis:
                vis.add(n); came[n]=cur; stack.append(n)
    return 0

def dijkstra(grid,start,end):
    t0=time.time()
    count=0
    pq=[(0,count,start)]
    dist={n:float("inf") for row in grid for n in row}
    dist[start]=0; came={}

    while pq:
        d,_,cur=heapq.heappop(pq)
        if cur==end:
            reconstruct(came,end,DIJKSTRA_COLOR)
            return time.time()-t0
        for n in cur.neighbors:
            nd=d+n.weight
            if nd<dist[n]:
                dist[n]=nd; came[n]=cur
                count+=1
                heapq.heappush(pq,(nd,count,n))
    return 0

def best_first(grid,start,end):
    t0=time.time()
    count=0
    pq=[(h(start,end),count,start)]
    came={}; vis={start}

    while pq:
        cur=heapq.heappop(pq)[2]
        if cur==end:
            reconstruct(came,end,BESTFS_COLOR)
            return time.time()-t0
        for n in cur.neighbors:
            if n not in vis:
                vis.add(n); came[n]=cur
                count+=1
                heapq.heappush(pq,(h(n,end),count,n))
    return 0

def main():
    grid=make_grid()
    start=None; end=None
    result_text=""
    selected_algo=""

    buttons=[
        ("A*", Button(750,60,180,50,"A*")),
        ("BFS", Button(950,60,180,50,"BFS")),
        ("DFS", Button(750,130,180,50,"DFS")),
        ("Dijkstra", Button(950,130,180,50,"Dijkstra")),
        ("BestFS", Button(850,200,180,50,"BestFS")),
        ("Clear", Button(850,270,180,50,"Clear"))
    ]

    run=True
    while run:
        win.fill(WHITE)
        draw_grid(grid)

        for name,btn in buttons:
            btn.draw(active=(name==selected_algo))

        info=[
            "INSTRUCTIONS:",
            "Left Click: Start(orange) → End(blue) → Walls",
            "Right Click: Add Danger (Red)",
            "Blocked roads: Black",
            "",
            "PURPOSE:",
            "Find safest & shortest evacuation path",
            "",
            "NOTE:",
            "BFS ignores danger",
            "A* avoids danger optimally",
            "",
            f"Selected: {selected_algo}",
            f"Time: {result_text}"
        ]

        y=350
        for line in info:
            txt=font.render(line,True,(0,0,0))
            win.blit(txt,(750,y))
            y+=25

        pygame.display.update()

        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                run=False

            if event.type==pygame.MOUSEBUTTONDOWN:
                pos=pygame.mouse.get_pos()

                if event.button==3:
                    if pos[0]<GRID_SIZE:
                        grid[pos[1]//CELL_SIZE][pos[0]//CELL_SIZE].make_danger()

                if event.button==1:

                    if start and end:
                        for row in grid:
                            for n in row:
                                n.neighbors=[]
                                if n.row<ROWS-1 and not grid[n.row+1][n.col].is_barrier():
                                    n.neighbors.append(grid[n.row+1][n.col])
                                if n.row>0 and not grid[n.row-1][n.col].is_barrier():
                                    n.neighbors.append(grid[n.row-1][n.col])
                                if n.col<ROWS-1 and not grid[n.row][n.col+1].is_barrier():
                                    n.neighbors.append(grid[n.row][n.col+1])
                                if n.col>0 and not grid[n.row][n.col-1].is_barrier():
                                    n.neighbors.append(grid[n.row][n.col-1])

                        if buttons[0][1].is_clicked(pos):
                            selected_algo="A*"
                            clear_paths(grid)
                            t=astar(grid,start,end)
                            result_text=f"{t:.6f} sec"

                        elif buttons[1][1].is_clicked(pos):
                            selected_algo="BFS"
                            clear_paths(grid)
                            t=bfs(grid,start,end)
                            result_text=f"{t:.6f} sec"

                        elif buttons[2][1].is_clicked(pos):
                            selected_algo="DFS"
                            clear_paths(grid)
                            t=dfs(grid,start,end)
                            result_text=f"{t:.6f} sec"

                        elif buttons[3][1].is_clicked(pos):
                            selected_algo="Dijkstra"
                            clear_paths(grid)
                            t=dijkstra(grid,start,end)
                            result_text=f"{t:.6f} sec"

                        elif buttons[4][1].is_clicked(pos):
                            selected_algo="BestFS"
                            clear_paths(grid)
                            t=best_first(grid,start,end)
                            result_text=f"{t:.6f} sec"

                    if buttons[5][1].is_clicked(pos):
                        grid=make_grid()
                        start=None
                        end=None
                        selected_algo=""
                        result_text=""

                    if pos[0]<GRID_SIZE:
                        node=grid[pos[1]//CELL_SIZE][pos[0]//CELL_SIZE]
                        if not start:
                            start=node; start.make_start()
                        elif not end:
                            end=node; end.make_end()
                        else:
                            node.make_barrier()

    pygame.quit()
    sys.exit()

main()