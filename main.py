import pygame
import sys
import random

pygame.init()
pygame.font.init()

w, h = pygame.display.Info().current_w, pygame.display.Info().current_h
on_desktop = w > h
SCREEN_WIDTH = 1080
SCREEN_HEIGHT = 608
CAPTION = "USA Simulator | Altamash Khan 233"
FPS = 60
clock = pygame.time.Clock()

if on_desktop:
	screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
else:
	screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption(CAPTION)

die_sound = pygame.mixer.Sound("sfx/blast.mp3")
bgm = pygame.mixer.music.load("sfx/underworks.mp3")
pygame.mixer.music.play(-1)

score_font = pygame.font.SysFont(None, 50)
score_surf = score_font.render("0", False, pygame.Color("white"))

ASSETS = {}

def load_assets():
	# Load NPC images
	boy_sprites = []
	for i in range(3):
		img = pygame.image.load(f"sprites/boy/run0{i}.png").convert()
		img.set_colorkey(img.get_at((0,0)))
		img = pygame.transform.scale(img, (80,80))
		boy_sprites.append(img)
	ASSETS['boy'] = boy_sprites
	
	# Load nuke image
	nuke_img = pygame.image.load("sprites/nuke.png").convert()
	nuke_img.set_colorkey(nuke_img.get_at((0,0)))
	nuke_img = pygame.transform.scale(nuke_img, (50,50))
	ASSETS['nuke'] = nuke_img

	# Load jet image
	jet_img = pygame.image.load("sprites/color_jet.png").convert()
	jet_img.set_colorkey(jet_img.get_at((0,0)))
	jetl = pygame.transform.smoothscale(jet_img, (120,120))
	jetr = pygame.transform.flip(jetl, True, False)
	ASSETS['jet_left'] = jetl
	ASSETS['jet_right'] = jetr

	# Load blast image
	blast = pygame.image.load("sprites/blast.png").convert()
	blast.set_colorkey(blast.get_at((0,0)))
	ASSETS['blast'] = pygame.transform.scale(blast, (150,150))

	# Load background image
	bg_img = pygame.image.load("sprites/landscape.png").convert()
	bg_img.set_colorkey(bg_img.get_at((0,0)))
	bg_img = pygame.transform.smoothscale_by(bg_img, SCREEN_WIDTH/bg_img.get_size()[0])
	ASSETS['bg'] = bg_img

load_assets()

class Nuke(pygame.sprite.Sprite):
	def __init__(self, position, speed, dir):
		super().__init__()
		
		self.image = ASSETS['nuke']
		self.image = pygame.transform.rotate(self.image, -45 if dir == -1 else 45)
		self.rect = self.image.get_rect(center=(position[0],position[1]+20))
		self.speed = speed
		self.t = 0
		self.is_blasted = False
		
	def update(self):
		if not self.is_blasted:
			self.rect.centery *= self.speed + 0.04
		if self.is_blasted:
			self.speed = 0
			if pygame.time.get_ticks() - self.t > 1000 * 0.2:
				self.kill()
		if self.rect.bottom > SCREEN_HEIGHT:
			self.is_blasted = True
			if not self.t:
				die_sound.play()
				self.t = pygame.time.get_ticks()
				pos = self.rect.center
				self.image = ASSETS['blast']
				self.rect = self.image.get_rect(centerx=pos[0], centery=pos[1]-20)

class NPC(pygame.sprite.Sprite):
	def __init__(self, type):
		super().__init__()
		
		# --- Animation Setup ---
		self.sprites = ASSETS.get(type, ASSETS['boy'])
		self.current_sprite = 0
		self.animation_speed = 0.2

		self.image = self.sprites[0]
		self.rect = self.image.get_rect(bottom=SCREEN_HEIGHT-10, centerx=random.randint(50,SCREEN_WIDTH-50))
		
		# --- Movement Physics ---
		self.base_speed = random.randint(2, 4)
		self.boost_speed = 7	  # Speed when running from corner
		self.direction = random.choice([-1, 1])
		
		self.is_boosted = False
		self.boost_start_time = 0
		self.boost_duration = 1000 # Boost lasts 1 second (1000ms)

	def update(self, jet_posx):
		current_time = pygame.time.get_ticks()
		
		# --- 1. HANDLE STATES ---
		
		# STATE A: Boosted (Running from wall)
		if self.is_boosted:
			current_speed = self.boost_speed
			# Check if boost is over
			if current_time - self.boost_start_time > self.boost_duration:
				self.is_boosted = False
		
		# STATE B: Normal Panic (Running from Jet)
		else:
			current_speed = self.base_speed
			if self.rect.centerx < jet_posx:
				self.direction = -1
			else:
				self.direction = 1

			# Wandering
			if abs(self.rect.centerx - jet_posx) > 300:
				if random.random() < 0.05: # 5% chance to change idle direction
					self.direction *= -1
				current_speed = 1 # Slow walk

		# --- 2. APPLY MOVEMENT ---
		self.rect.centerx += current_speed * self.direction

		if self.rect.left < 0:
			self.rect.left = 0
			self.activate_boost(1)
			
		elif self.rect.right > SCREEN_WIDTH:
			self.rect.right = SCREEN_WIDTH
			self.activate_boost(-1)

		self.animate(current_speed)
		
		# --- 5. COLLISION ---
		if nukes:
			if self.rect.collidelist([i.rect for i in nukes]) != -1:
				global total_score, nuke_counter
				total_score += 1
				nuke_counter += 1
				self.kill()

	def activate_boost(self, new_dir):
		"""Called when hitting a wall to trigger the sprint"""
		if not self.is_boosted:
			self.is_boosted = True
			self.direction = new_dir
			self.boost_start_time = pygame.time.get_ticks()

	def animate(self, speed):
		self.current_sprite += self.animation_speed
		if self.current_sprite >= len(self.sprites):
			self.current_sprite = 0
			
		img = self.sprites[int(self.current_sprite)]

		if self.direction == -1:
			img = pygame.transform.flip(img, True, False)
			
		self.image = img

nuke_sprite = ASSETS['nuke']
nuke_sprite = pygame.transform.smoothscale(nuke_sprite, (50,50))
nuke_sprite = pygame.transform.rotate(nuke_sprite, 45)

total_nukes = 3
total_score = 0
nukes_per_score = 4
nuke_counter = 0

bg = ASSETS['bg']
bg_surf = pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT), pygame.SRCALPHA)
bg_surf.fill((0,0,0,150))

left_touch, right_touch = False, False

jetl = ASSETS['jet_left']
jetr = ASSETS['jet_right']
jet_rect = jetl.get_rect(center=(SCREEN_WIDTH//2,50))
jet_dir = -1
jet_pspeed = 1
jet_aspeed = 10

nukes = pygame.sprite.Group()
nuke_speed = 1.04
nuke_cooldown = 0.4
nuke_timer = pygame.time.get_ticks()
is_nukable = True

npcs = pygame.sprite.Group()
max_npcs = 20
npc_spawn_time = 2
npc_timer = pygame.time.get_ticks()

star_surf = pygame.Surface((3,3)).convert()
star_surf.fill(pygame.Color("white"))
star_pos = [(random.randint(0,SCREEN_WIDTH),random.randint(0,SCREEN_HEIGHT//2)) for _ in range(50)]

def release_nuke():
	global total_nukes
	global nuke_timer
	nuke_timer = pygame.time.get_ticks()
	new_nuke = Nuke(jet_rect.center, nuke_speed, jet_dir)
	nukes.add(new_nuke)
	total_nukes -= 1

running = True
while running:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False
		elif event.type == pygame.FINGERDOWN:
			if event.x < 0.4:
				left_touch = True
			elif event.x > 0.6:
				right_touch = True
			else:
				timer = pygame.time.get_ticks() - nuke_timer
				if timer > nuke_cooldown * 1000:
					release_nuke()
				
		elif event.type == pygame.FINGERUP:
			if event.x  < 0.4:
				left_touch = False
			elif event.x > 0.6:
				right_touch = False
	
	# --- Keyboard Clicks ---
	if on_desktop:
		keys = pygame.key.get_pressed()
		if keys[pygame.K_LEFT]:
			left_touch = True
		else:
			left_touch = False
		if keys[pygame.K_RIGHT]:
			right_touch = True
		else:
			right_touch = False
		if keys[pygame.K_SPACE]:
			timer = pygame.time.get_ticks() - nuke_timer
			if timer > nuke_cooldown * 1000:
				release_nuke()

	# --- Game Logic ---
	if nuke_counter >= nukes_per_score:
		total_nukes += 1
		nuke_counter -= nukes_per_score
		score_surf = score_font.render(f"{total_score}", False, pygame.Color("white"))
	nukes.update()
	npcs.update(jet_rect.centerx)
	if pygame.time.get_ticks() - npc_timer > npc_spawn_time * 1000:
		if len(npcs) < max_npcs:
			for _ in range(max_npcs-len(npcs)):
				npcs.add(NPC('boy'))
			npc_timer = pygame.time.get_ticks()
	if left_touch:
		jet_dir = -1
	elif right_touch:
		jet_dir = 1
	jet_rect.centerx += (jet_aspeed if left_touch or right_touch else jet_pspeed) * jet_dir
	if jet_rect.left < - 60:
		jet_rect.right = SCREEN_WIDTH + 60
	elif jet_rect.right > SCREEN_WIDTH + 60:
		jet_rect.left = -60

	# --- Drawing ---
	screen.fill(pygame.Color("black"))

	# Draw game objects here
	#pygame.draw.rect(screen, pygame.Color("lightblue"), (0,0,SCREEN_WIDTH,SCREEN_HEIGHT))

	# --- Update the display ---
	for pos in star_pos:
		screen.blit(star_surf, pos)
	screen.blit(bg, (0,218))
	screen.blit(bg_surf, (0,0))
	npcs.draw(screen)
	nukes.draw(screen)
	screen.blit(jetr if jet_dir == 1 else jetl, jet_rect)
	screen.blit(score_surf, (20,20))
	for i in range(total_nukes+1):
		screen.blit(nuke_sprite,((SCREEN_WIDTH-20)-(i*50),0))
	pygame.display.flip()
	pygame.display.update()

	# --- Cap the frame rate ---
	clock.tick(FPS)

pygame.quit()
sys.exit()