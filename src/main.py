import pygame

pygame.init()

import os

GAME_WIDTH = 400
GAME_HEIGHT = 300


screen = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
pygame.display.set_caption("Box Dungeon")

color = int(1834)

clock = pygame.time.Clock() #used for game loop



PLAYER_X = GAME_WIDTH/2
PLAYER_Y = GAME_HEIGHT/2
PLAYER_WIDTH = 70
PLAYER_HEIGHT = 75
PLAYER_DISTANCE = 5




#images
background_image = pygame.image.load(os.path.join("images", "Cave_background.png"))
player_image = pygame.image.load(os.path.join("images","Box.png"))
player_image = pygame.transform.scale(player_image, (PLAYER_WIDTH, PLAYER_HEIGHT))

class Player(pygame.Rect):
  def __init__(self):
     pygame.Rect.__init__(self, PLAYER_X, PLAYER_Y, PLAYER_WIDTH, PLAYER_HEIGHT)
     self.image = player_image

player = Player()


def draw():
 screen.fill("grey")
 screen.blit(background_image, (0,0))
 screen.blit(player.image, player)

running = True
while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False
      pygame.quit()
      exit()
 
    '''if event.type == pygame.KEYDOWN:
      if event.key in (pygame.K_UP, pygame.K_w):
        player.y -= 5
      if event.key in (pygame.K_DOWN, pygame.K_s):
        player.y += 5
      if event.key in (pygame.K_RIGHT, pygame.K_d):
        player.x += 5
      if event.key in (pygame.K_LEFT, pygame.K_a):
        player.x -= 5'''
    
  keys = pygame.key.get_pressed()
  if (keys[pygame.K_UP] or keys[pygame.K_w]) and player.y - PLAYER_DISTANCE >= 0:
     player.y -= PLAYER_DISTANCE   
  if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and player.y + player.height - 20 + PLAYER_DISTANCE <= 300:
     player.y += PLAYER_DISTANCE
  if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player.x + PLAYER_DISTANCE + PLAYER_WIDTH <= 400:
     player.x += PLAYER_DISTANCE 
  if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player.x - PLAYER_DISTANCE >= 0:
     player.x -= PLAYER_DISTANCE


  draw()

  pygame.display.update()
  clock.tick(60) #60 fps



# main.py
from dungeon import Dungeon

# After generating your graph, rooms, and corridors
dungeon = Dungeon(graph, rooms, corridors)

# Inside your draw() function:
def draw():
    screen.fill("grey")
    screen.blit(background_image, (0,0))
    dungeon.draw(screen)
    screen.blit(player.image, player)