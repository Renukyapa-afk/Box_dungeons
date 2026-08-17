# src/main.py
import pygame
import os
from src.level import generate_level
from src.dungeon import Dungeon
from src.player import Player

pygame.init()

# -------------------
# Game window
# -------------------
GAME_WIDTH = 400
GAME_HEIGHT = 300
screen = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
pygame.display.set_caption("Box Dungeon")
clock = pygame.time.Clock()

PLAYER_DISTANCE = 5

# -------------------
# Images
# -------------------
background_image = pygame.image.load(os.path.join("images", "Cave_background.png"))
PLAYER_WIDTH, PLAYER_HEIGHT = 70, 75
player_image = pygame.image.load(os.path.join("images","Box.png"))
player_image = pygame.transform.scale(player_image, (PLAYER_WIDTH, PLAYER_HEIGHT))
PLAYER_X, PLAYER_Y = GAME_WIDTH / 2, GAME_HEIGHT / 2

# -------------------
# Player class
# -------------------
player = Player(PLAYER_X, PLAYER_Y, PLAYER_WIDTH, PLAYER_HEIGHT, player_image)

# -------------------
# Generate dungeon
# -------------------
graph, rooms, corridors = generate_level(number_of_nodes=30, seed_used=42)
dungeon = Dungeon(graph, rooms, corridors)

# -------------------
# Draw function
# -------------------
def draw():
    screen.fill("grey")
    screen.blit(background_image, (0,0))
    dungeon.draw(screen)
    screen.blit(player.image, player)

# -------------------
# Main loop
# -------------------
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            pygame.quit()
            exit()

    # -------------------
    # Player movement
    # -------------------
    keys = pygame.key.get_pressed()
    if (keys[pygame.K_UP] or keys[pygame.K_w]) and player.y - PLAYER_DISTANCE >= 0:
        player.y -= PLAYER_DISTANCE   
    if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and player.y + player.height - 20 + PLAYER_DISTANCE <= GAME_HEIGHT:
        player.y += PLAYER_DISTANCE
    if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player.x + PLAYER_DISTANCE + PLAYER_WIDTH <= GAME_WIDTH:
        player.x += PLAYER_DISTANCE 
    if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player.x - PLAYER_DISTANCE >= 0:
        player.x -= PLAYER_DISTANCE

    draw()
    pygame.display.update()