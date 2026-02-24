import pygame
import random
import math

pygame.init()

w, h = pygame.display.Info().current_w, pygame.display.Info().current_h
on_desktop = w > h
screen_width = 800
screen_height = 800 # 608 for 16:9
center = (screen_width//2, screen_height//2)
if on_desktop:
    screen = pygame.display.set_mode((screen_width, screen_height))
else:
    screen = pygame.display.set_mode((screen_width, screen_height), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption("My Pygame Window")
clock = pygame.time.Clock()

score = 0
score_font = pygame.font.SysFont(None, 80)
score_surf = score_font.render(f"Score: {score}",False,pygame.Color('white'))

class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.radius = 20
        self.speed = 5
        
        choice = random.choice(['LEFT','RIGHT','TOP','BOTTOM'])
        match choice:
            case 'LEFT':
                self.pos = [0.0, float(random.randint(0, screen_height))]
            case 'RIGHT':
                self.pos = [float(screen_width), float(random.randint(0, screen_height))]
            case 'TOP':
                self.pos = [float(random.randint(0, screen_width)), 0.0]
            case 'BOTTOM':
                self.pos = [float(random.randint(0, screen_width)), float(screen_height)]
                
    def update(self, player_pos):
        # Find the distance between the enemy and the player
        dx = player_pos[0] - self.pos[0]
        dy = player_pos[1] - self.pos[1]
        
        # Enemy collision with player
        if math.hypot(dx, dy) < self.radius*2:
            global score
            score = -1 # It's game over
        
        # Calculate the angle in radians
        angle = math.atan2(dy, dx)
        
        # Move the enemy along that angle
        self.pos[0] += self.speed * math.cos(angle)
        self.pos[1] += self.speed * math.sin(angle)
        
        # Draw the enemy (rounding coordinates is safer for Pygame drawing)
        draw_pos = (round(self.pos[0]), round(self.pos[1]))
        pygame.draw.circle(screen, pygame.Color('red'), draw_pos, self.radius)

player_radius = 20
player_pos = list(center) 
player_speed = 5

enemy_group = pygame.sprite.Group()

bullet = pygame.Surface((8,30), pygame.SRCALPHA)
bullet.fill(pygame.Color('darkgreen'))
rotated_bullet = bullet
bullet_rect = bullet.get_rect(center=player_pos)
bullet_speed = 20
is_shooting = False
bullet_angler = 0 # Bullet angle in radians

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.FINGERDOWN:
            if not is_shooting:
                x, y = event.x*screen_width, event.y*screen_height
                dx = x - player_pos[0] 
                dy = y - player_pos[1]
                bullet_angler = math.atan2(dy, dx)
                rotated_bullet = bullet
                rotated_bullet = pygame.transform.rotate(bullet,-math.degrees(bullet_angler)-90)
                bullet_rect.center = player_pos # Start bullet at player
                is_shooting = True
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if not is_shooting:
                x, y = event.pos
                dx = x - player_pos[0] 
                dy = y - player_pos[1]
                bullet_angler = math.atan2(dy, dx)
                rotated_bullet = bullet
                rotated_bullet = pygame.transform.rotate(bullet,-math.degrees(bullet_angler)-90)
                bullet_rect.center = player_pos # Start bullet at player
                is_shooting = True

    screen.fill(pygame.Color("grey")) # BG

    # WASD Movement Logic with screen boundaries
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a] and player_pos[0] - player_radius > 0:
        player_pos[0] -= player_speed
    if keys[pygame.K_d] and player_pos[0] + player_radius < screen_width:
        player_pos[0] += player_speed
    if keys[pygame.K_w] and player_pos[1] - player_radius > 0:
        player_pos[1] -= player_speed
    if keys[pygame.K_s] and player_pos[1] + player_radius < screen_height:
        player_pos[1] += player_speed

    # Reset after game over
    if score == -1:
        is_shooting = False
        player_pos = list(center) # Reset player to center
        bullet_rect.center = player_pos
        enemy_group.empty() # Remove all enemies
        score = 0
        score_surf = score_font.render(f"Score: {score}",False,pygame.Color('white')) # Update score

    # Enemy spawner
    if random.randint(0,60) == 1:
        enemy_group.add(Enemy())

    # World boundary for bullet
    if bullet_rect.right>screen_width or bullet_rect.left<0 or bullet_rect.top<0 or bullet_rect.bottom>screen_height:
        is_shooting = False

    # Bullet movement
    if is_shooting:
        posx = float(bullet_rect.centerx)
        posy = float(bullet_rect.centery)
        posx += bullet_speed * math.cos(bullet_angler)
        posy += bullet_speed * math.sin(bullet_angler)
        bullet_rect.centerx = round(posx)
        bullet_rect.centery = round(posy)
        rotated_rect = rotated_bullet.get_rect(center=bullet_rect.center)
        screen.blit(rotated_bullet, rotated_rect)

        # Collision between bullet and enemy
        for enemy in enemy_group.sprites():
            distance = math.hypot(bullet_rect.centerx - enemy.pos[0], bullet_rect.centery - enemy.pos[1])
            if distance < enemy.radius*2:
                enemy.kill()
                score += 1
                score_surf = score_font.render(f"Score: {score}",False,pygame.Color('white'))
                is_shooting = False # Stop the bullet
                break # Stop checking other enemies

    # Drawing
    player_draw_pos = (round(player_pos[0]), round(player_pos[1]))
    pygame.draw.circle(screen,pygame.Color('green'),player_draw_pos,player_radius)
    
    enemy_group.update(player_pos)
    screen.blit(score_surf,(10,10))

    # Update the display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()