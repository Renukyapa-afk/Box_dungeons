import pygame

pygame.init()

screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Box Dungeon")

color = int(1834)

clock = pygame.time.Clock() #used for game loop

player = pygame.Rect(200, 200, 140, 32)

#images
character_image = pygame.image.load("images\")


def draw():
 screen.fill("grey")
 pygame.draw.rect(screen, "blue", player)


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
  if keys[pygame.K_UP] or keys[pygame.K_w]:
     player.y -= 5   
  if keys[pygame.K_DOWN] or keys[pygame.K_s]:
     player.y += 5
  if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
     player.x += 5 
  if keys[pygame.K_LEFT] or keys[pygame.K_a]:
     player.x -= 5


  draw()

  pygame.display.update()
  clock.tick(60) #60 fps



