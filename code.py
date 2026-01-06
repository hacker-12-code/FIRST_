import pygame
import random
import sys

# /D:/Alien_game/code.py
# Simple Alien Shooter using pygame
# Run: python code.py


# Config
#hi
WIDTH, HEIGHT = 800, 600
FPS = 60
PLAYER_SPEED = 5
BULLET_SPEED = -10
ALIEN_ROWS = 4
ALIEN_COLS = 8
ALIEN_X_SPACING = 70
ALIEN_Y_SPACING = 55
ALIEN_SPEED_X = 1
ALIEN_DROP = 20
ALIEN_FIRE_CHANCE = 0.001  # chance per frame per alien to drop a bomb

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Alien Game")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)

# Entities
player = pygame.Rect(WIDTH // 2 - 20, HEIGHT - 60, 40, 30)
player_color = (0, 200, 255)

bullets = []  # player bullets (Rect)
bombs = []    # alien bombs (Rect)

aliens = []
for row in range(ALIEN_ROWS):
    for col in range(ALIEN_COLS):
        x = 60 + col * ALIEN_X_SPACING
        y = 50 + row * ALIEN_Y_SPACING
        aliens.append(pygame.Rect(x, y, 40, 28))
alien_color = (200, 50, 50)
alien_dir = 1
score = 0
game_over = False

def reset():
    global bullets, bombs, aliens, alien_dir, score, game_over, player
    bullets = []
    bombs = []
    aliens = []
    for row in range(ALIEN_ROWS):
        for col in range(ALIEN_COLS):
            x = 60 + col * ALIEN_X_SPACING
            y = 50 + row * ALIEN_Y_SPACING
            aliens.append(pygame.Rect(x, y, 40, 28))
    alien_dir = 1
    score = 0
    game_over = False
    player.x = WIDTH // 2 - player.w // 2

def draw_text(s, x, y, color=(255,255,255)):
    surf = font.render(s, True, color)
    screen.blit(surf, (x, y))

while True:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset()

    keys = pygame.key.get_pressed()
    if not game_over:
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += PLAYER_SPEED
        player.x = max(0, min(WIDTH - player.w, player.x))
        if keys[pygame.K_SPACE]:
            # fire bullet (limit rate by small cooldown via dt)
            if not bullets or bullets[-1].y < player.y - 100:
                bullets.append(pygame.Rect(player.centerx - 4, player.y - 10, 8, 10))

    # Update bullets
    for b in bullets[:]:
        b.y += BULLET_SPEED
        if b.bottom < 0:
            bullets.remove(b)

    # Update bombs
    for bomb in bombs[:]:
        bomb.y += 4
        if bomb.top > HEIGHT:
            bombs.remove(bomb)
        elif bomb.colliderect(player):
            game_over = True

    # Alien movement
    if not game_over:
        move_x = ALIEN_SPEED_X * alien_dir
        edge_hit = False
        for a in aliens:
            a.x += move_x
            if a.right >= WIDTH - 10 or a.left <= 10:
                edge_hit = True
        if edge_hit:
            alien_dir *= -1
            for a in aliens:
                a.y += ALIEN_DROP
                # if aliens reach player area -> game over
                if a.bottom >= player.top:
                    game_over = True

        # aliens randomly drop bombs
        for a in aliens:
            if random.random() < ALIEN_FIRE_CHANCE:
                bombs.append(pygame.Rect(a.centerx - 4, a.bottom, 8, 12))

    # Collisions: bullets vs aliens
    for b in bullets[:]:
        for a in aliens[:]:
            if b.colliderect(a):
                try:
                    bullets.remove(b)
                except ValueError:
                    pass
                try:
                    aliens.remove(a)
                except ValueError:
                    pass
                score += 10
                break

    # Collisions: bombs vs player handled above
    # Bombs vs bullets (optional)
    for bomb in bombs[:]:
        for b in bullets[:]:
            if bomb.colliderect(b):
                try:
                    bombs.remove(bomb)
                except ValueError:
                    pass
                try:
                    bullets.remove(b)
                except ValueError:
                    pass
                score += 1
                break

    # Win condition
    if not aliens and not game_over:
        game_over = True

    # Draw
    screen.fill((10, 10, 30))
    # Player
    pygame.draw.rect(screen, player_color, player)
    # Bullets
    for b in bullets:
        pygame.draw.rect(screen, (255, 255, 0), b)
    # Bombs
    for bomb in bombs:
        pygame.draw.rect(screen, (255, 100, 0), bomb)
    # Aliens
    for a in aliens:
        pygame.draw.rect(screen, alien_color, a)
        # simple eyes
        pygame.draw.circle(screen, (255,255,255), (a.x+12, a.y+8), 3)
        pygame.draw.circle(screen, (255,255,255), (a.x+28, a.y+8), 3)

    draw_text(f"Score: {score}", 10, 10)

    if game_over:
        msg = "You Win!" if not aliens else "Game Over"
        draw_text(msg + "  Press R to restart", WIDTH//2 - 140, HEIGHT//2 - 10, (255,255,0))

    pygame.display.flip()