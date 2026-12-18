
import pygame
import random
import sys

pygame.init()

WIDTH = 800
HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Car Racing Game")

clock = pygame.time.Clock()

# Colors
GREEN = (35, 125, 45)
ROAD = (55, 55, 55)
WHITE = (255, 255, 255)
RED = (220, 30, 30)
BLUE = (30, 130, 230)
YELLOW = (240, 210, 30)
BLACK = (0, 0, 0)

font = pygame.font.SysFont("Arial", 25)
small_font = pygame.font.SysFont("Arial", 19)

# Road settings
ROAD_LEFT = 170
ROAD_WIDTH = 460
LANE_WIDTH = ROAD_WIDTH // 3

LANES = [
    ROAD_LEFT + LANE_WIDTH // 2,
    ROAD_LEFT + LANE_WIDTH + LANE_WIDTH // 2,
    ROAD_LEFT + 2 * LANE_WIDTH + LANE_WIDTH // 2
]

# Player settings
CAR_WIDTH = 45
CAR_HEIGHT = 75
player_lane = 1
player_y = 510

# Jump settings
is_jumping = False
jump_timer = 0
JUMP_DURATION = 45
jump_height = 0

# Traffic
traffic = []
spawn_timer = 0
road_line_y = 0

# Game information
score = 0
distance = 0
collisions = 0
game_over = False

# Draw car
def draw_car(x, y, color, jump=0):

    draw_y = y - jump

    # Shadow
    pygame.draw.ellipse(
        screen, BLACK,
        (x - 24, y + 60, 48, 15)
    )

    # Car body
    pygame.draw.rect(
        screen, color,
        (x - CAR_WIDTH // 2, draw_y, CAR_WIDTH, CAR_HEIGHT),
        border_radius=8
    )

    # Windows
    pygame.draw.rect(
        screen, BLACK,
        (x - 14, draw_y + 12, 28, 20),
        border_radius=4
    )

    pygame.draw.rect(
        screen, BLACK,
        (x - 14, draw_y + 45, 28, 18),
        border_radius=4
    )

# Create traffic
def create_traffic():

    lane = random.randint(0, 2)

    traffic.append({
        "lane": lane,
        "y": -CAR_HEIGHT,
        "speed": random.randint(4, 7),
        "color": random.choice([BLUE, YELLOW, WHITE])
    })

# Reset game
def reset_game():

    global player_lane, traffic, score
    global distance, game_over, spawn_timer
    global is_jumping, jump_timer, jump_height

    player_lane = 1
    traffic = []
    score = 0
    distance = 0
    spawn_timer = 0
    game_over = False
    is_jumping = False
    jump_timer = 0
    jump_height = 0

# Main loop
running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if not game_over:

                if event.key == pygame.K_LEFT:
                    player_lane = max(0, player_lane - 1)

                if event.key == pygame.K_RIGHT:
                    player_lane = min(2, player_lane + 1)

                if event.key == pygame.K_SPACE and not is_jumping:
                    is_jumping = True
                    jump_timer = 0

            if game_over and event.key == pygame.K_r:
                reset_game()

    if not game_over:

        # Traffic generation
        spawn_timer += 1

        if spawn_timer >= 45:
            create_traffic()
            spawn_timer = 0

        # Move traffic
        for car in traffic:
            car["y"] += car["speed"]

        traffic = [
            car for car in traffic
            if car["y"] < HEIGHT
        ]

        # Road movement
        road_line_y = (road_line_y + 5) % 100

        # Jump animation
        if is_jumping:

            jump_timer += 1

            # Parabolic jump
            progress = jump_timer / JUMP_DURATION
            jump_height = int(100 * 4 * progress * (1 - progress))

            if jump_timer >= JUMP_DURATION:
                is_jumping = False
                jump_height = 0

        # Score
        score += 1
        distance += 1

        # Collision detection
        player_rect = pygame.Rect(
            LANES[player_lane] - CAR_WIDTH // 2,
            player_y - jump_height,
            CAR_WIDTH,
            CAR_HEIGHT
        )

        for car in traffic:

            traffic_rect = pygame.Rect(
                LANES[car["lane"]] - CAR_WIDTH // 2,
                int(car["y"]),
                CAR_WIDTH,
                CAR_HEIGHT
            )

            if player_rect.colliderect(traffic_rect):

                game_over = True
                collisions += 1
                break

    # Draw background
    screen.fill(GREEN)

    # Road
    pygame.draw.rect(
        screen, ROAD,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    # Road boundaries
    pygame.draw.line(
        screen, WHITE,
        (ROAD_LEFT, 0),
        (ROAD_LEFT, HEIGHT), 5
    )

    pygame.draw.line(
        screen, WHITE,
        (ROAD_LEFT + ROAD_WIDTH, 0),
        (ROAD_LEFT + ROAD_WIDTH, HEIGHT), 5
    )

    # Lane markings
    for y in range(-100, HEIGHT, 100):

        current_y = y + road_line_y

        pygame.draw.line(
            screen, WHITE,
            (ROAD_LEFT + LANE_WIDTH, current_y),
            (ROAD_LEFT + LANE_WIDTH, current_y + 45), 4
        )

        pygame.draw.line(
            screen, WHITE,
            (ROAD_LEFT + 2 * LANE_WIDTH, current_y),
            (ROAD_LEFT + 2 * LANE_WIDTH, current_y + 45), 4
        )

    # Traffic cars
    for car in traffic:

        draw_car(
            LANES[car["lane"]],
            int(car["y"]),
            car["color"]
        )

    # Main player car
    draw_car(
        LANES[player_lane],
        player_y,
        RED,
        jump_height
    )

    # Information
    screen.blit(
        font.render("CAR RACING GAME", True, WHITE),
        (20, 15)
    )

    screen.blit(
        small_font.render("Score: " + str(score), True, WHITE),
        (20, 60)
    )

    screen.blit(
        small_font.render("Distance: " + str(distance), True, WHITE),
        (20, 90)
    )

    screen.blit(
        small_font.render("Collisions: " + str(collisions), True, WHITE),
        (20, 120)
    )

    screen.blit(
        small_font.render("LEFT / RIGHT: Move", True, WHITE),
        (20, 160)
    )

    screen.blit(
        small_font.render("SPACE: Jump", True, WHITE),
        (20, 190)
    )

    # Game over
    if game_over:

        screen.blit(
            font.render("GAME OVER", True, RED),
            (WIDTH // 2 - 80, 270)
        )

        screen.blit(
            small_font.render("Press R to restart", True, WHITE),
            (WIDTH // 2 - 85, 315)
        )

    pygame.display.update()

pygame.quit()
sys.exit()
