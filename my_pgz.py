import pgzrun
import copy

# Налаштування екрана
WIDTH = 800
HEIGHT = 600
TILE_SIZE = 20
COLUMNS = WIDTH // TILE_SIZE
ROWS = HEIGHT // TILE_SIZE

# Стан клітинок
SEA = 0    # Захоплена територія
LAND = 1   # Територія, яку треба захопити
TRACE = 2  # Шлях гравця

# Кольори
COLOR_SEA = (0, 0, 150)
COLOR_LAND = (100, 100, 100)
COLOR_TRACE = (255, 255, 255)

# Глобальні змінні
grid = []
player_pos = [0, 0]
direction = [0, 0]
land_enemies = [{"pos": [COLUMNS//2, ROWS//2], "dir": [1, 1]}]

def init_grid():
    global grid
    # Створюємо рамку: SEA по краях, LAND всередині
    grid = []
    for r in range(ROWS):
        row = []
        for c in range(COLUMNS):
            if r < 2 or r > ROWS - 3 or c < 2 or c > COLUMNS - 3:
                row.append(SEA)
            else:
                row.append(LAND)
        grid.append(row)

init_grid()

def draw():
    screen.clear()
    for r in range(ROWS):
        for c in range(COLUMNS):
            color = COLOR_SEA
            if grid[r][c] == LAND: color = COLOR_LAND
            elif grid[r][c] == TRACE: color = COLOR_TRACE
            
            screen.draw.filled_rect(
                Rect((c * TILE_SIZE, r * TILE_SIZE), (TILE_SIZE , TILE_SIZE )), 
                color
            )
    
    # Малюємо гравця (червоний квадрат)
    screen.draw.filled_rect(
        Rect((player_pos[0] * TILE_SIZE, player_pos[1] * TILE_SIZE), (TILE_SIZE, TILE_SIZE)), 
        (255, 0, 0)
    )
    
    # Малюємо ворогів
    for e in land_enemies:
        screen.draw.filled_circle((e["pos"][0] * TILE_SIZE + 10, e["pos"][1] * TILE_SIZE + 10), 8, (255, 255, 0))

# Додайте ці змінні до глобальних налаштувань
move_delay = 5  # Що менше число, то швидша гра (1 - дуже швидко, 10 - повільно)
frame_count = 0

def update():
    global frame_count
    frame_count += 1
    
    # Рух відбувається лише тоді, коли кадр кратний затримці
    if frame_count % move_delay == 0:
        move_player()
        move_enemies()

def move_player():
    global direction
    if keyboard.left: direction = [-1, 0]
    elif keyboard.right: direction = [1, 0]
    elif keyboard.up: direction = [0, -1]
    elif keyboard.down: direction = [0, 1]

    new_x = player_pos[0] + direction[0]
    new_y = player_pos[1] + direction[1]

    if 0 <= new_x < COLUMNS and 0 <= new_y < ROWS:
        if grid[new_y][new_x] == TRACE:
            init_grid() # Врізався у свій слід - програв
            player_pos[0], player_pos[1] = 0, 0
            return

        player_pos[0], player_pos[1] = new_x, new_y
        
        if grid[new_y][new_x] == LAND:
            grid[new_y][new_x] = TRACE
        elif grid[new_y][new_x] == SEA and any(TRACE in row for row in grid):
            capture_land()

def move_enemies():
    for e in land_enemies:
        nx = e["pos"][0] + e["dir"][0]
        ny = e["pos"][1] + e["dir"][1]
        
        # Відбивання від стінок (SEA) або краю
        if not (0 <= nx < COLUMNS) or grid[e["pos"][1]][nx] == SEA:
            e["dir"][0] *= -1
        else:
            e["pos"][0] = nx
            
        if not (0 <= ny < ROWS) or grid[ny][e["pos"][0]] == SEA:
            e["dir"][1] *= -1
        else:
            e["pos"][1] = ny
        
        # Перевірка зіткнення зі слідом гравця
        if grid[e["pos"][1]][e["pos"][0]] == TRACE:
            init_grid()
            player_pos[0], player_pos[1] = 0, 0

def capture_land():
    global grid
    # 1. Замінюємо весь TRACE на SEA
    for r in range(ROWS):
        for c in range(COLUMNS):
            if grid[r][c] == TRACE:
                grid[r][c] = SEA
    
    # 2. Алгоритм заливки (Flood Fill)
    # Позначаємо всі зони LAND, де є вороги
    temp_grid = copy.deepcopy(grid)
    
    def flood_fill(x, y):
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if 0 <= cx < COLUMNS and 0 <= cy < ROWS and temp_grid[cy][cx] == LAND:
                temp_grid[cy][cx] = -1 # Тимчасова мітка "тут ворог"
                stack.extend([(cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)])

    for e in land_enemies:
        flood_fill(e["pos"][0], e["pos"][1])
    
    # 3. Все, що залишилося LAND і не було позначено ворогами — стає SEA
    for r in range(ROWS):
        for c in range(COLUMNS):
            if temp_grid[r][c] == LAND:
                grid[r][c] = SEA
            elif temp_grid[r][c] == -1:
                grid[r][c] = LAND

pgzrun.go()
