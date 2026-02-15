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

# --- Sound Setup ---
try:
	die_sound = pygame.mixer.Sound("sfx/blast.mp3")
	bgm = pygame.mixer.music.load("sfx/underworks.mp3")
	pygame.mixer.music.play(-1)
except:
	pass 

# --- Fonts ---
def get_font(size):
	try:
		return pygame.font.Font("fonts/texturina.ttf", size)
	except:
		return pygame.font.SysFont(None, size)

score_font = get_font(50)
game_over_font = get_font(80)
button_font = get_font(40)
disclaimer_header_font = get_font(60)
disclaimer_text_font = get_font(30)
your_score_font = get_font(50)

ASSETS = {}

def load_assets():
	# 1. Boy
	boy_sprites = []
	for i in range(3):
		try:
			img = pygame.image.load(f"sprites/boy/run0{i}.png").convert()
			img.set_colorkey(img.get_at((0,0)))
		except:
			img = pygame.Surface((80,80))
			img.fill((50, 200, 50))
		img = pygame.transform.scale(img, (80,80))
		boy_sprites.append(img)
	ASSETS['boy'] = boy_sprites
	
	# 2. Nuke
	try:
		nuke_img = pygame.image.load("sprites/nuke.png").convert()
		nuke_img.set_colorkey(nuke_img.get_at((0,0)))
	except:
		nuke_img = pygame.Surface((50,50))
		nuke_img.fill((255, 0, 0))
	nuke_img = pygame.transform.scale(nuke_img, (50,50))
	ASSETS['nuke'] = nuke_img

	# 3. Jet
	try:
		jet_img = pygame.image.load("sprites/color_jet.png").convert()
		jet_img.set_colorkey(jet_img.get_at((0,0)))
	except:
		jet_img = pygame.Surface((120,40))
		jet_img.fill((100, 100, 255))
	jetl = pygame.transform.smoothscale(jet_img, (120,120))
	jetr = pygame.transform.flip(jetl, True, False)
	ASSETS['jet_left'] = jetl
	ASSETS['jet_right'] = jetr

	# 4. Blast
	try:
		blast = pygame.image.load("sprites/blast.png").convert()
		blast.set_colorkey(blast.get_at((0,0)))
	except:
		blast = pygame.Surface((150,150))
		blast.fill((255, 100, 0))
	ASSETS['blast'] = pygame.transform.scale(blast, (150,150))

	# 5. Background
	try:
		bg_img = pygame.image.load("sprites/dark_bg.png").convert()
		bg_img.set_colorkey(bg_img.get_at((0,0)))
	except:
		bg_img = pygame.Surface((SCREEN_WIDTH, 400))
		bg_img.fill((50, 50, 50))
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
				try: die_sound.play()
				except: pass
				self.t = pygame.time.get_ticks()
				pos = self.rect.center
				self.image = ASSETS['blast']
				self.rect = self.image.get_rect(centerx=pos[0], centery=pos[1]-20)

class NPC(pygame.sprite.Sprite):
	def __init__(self, type):
		super().__init__()
		self.sprites = ASSETS.get(type, ASSETS['boy'])
		self.current_sprite = 0
		self.animation_speed = 0.15
		self.image = self.sprites[0]
		self.rect = self.image.get_rect(bottom=SCREEN_HEIGHT-10, centerx=random.randint(50,SCREEN_WIDTH-50))
		self.base_speed = random.randint(2, 4)
		self.boost_speed = 7
		self.direction = random.choice([-1, 1])
		self.is_boosted = False
		self.boost_start_time = 0
		self.boost_duration = 1000 

	def update(self, jet_posx):
		current_time = pygame.time.get_ticks()
		if self.is_boosted:
			current_speed = self.boost_speed
			if current_time - self.boost_start_time > self.boost_duration:
				self.is_boosted = False
		else:
			current_speed = self.base_speed
			if self.rect.centerx < jet_posx:
				self.direction = -1
			else:
				self.direction = 1
			if abs(self.rect.centerx - jet_posx) > 300:
				if random.random() < 0.05:
					self.direction *= -1
				current_speed = 1 
		self.rect.centerx += current_speed * self.direction
		if self.rect.left < 0:
			self.rect.left = 0
			self.activate_boost(1)
		elif self.rect.right > SCREEN_WIDTH:
			self.rect.right = SCREEN_WIDTH
			self.activate_boost(-1)
		self.animate(current_speed)
		
		if nukes:
			if self.rect.collidelist([i.rect for i in nukes]) != -1:
				global total_score, nuke_counter
				total_score += 1
				nuke_counter += 1
				self.kill()

	def activate_boost(self, new_dir):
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

# --- Global Variables ---
nuke_sprite = ASSETS['nuke']
nuke_sprite = pygame.transform.smoothscale(nuke_sprite, (50,50))
nuke_sprite = pygame.transform.rotate(nuke_sprite, 45)

bg = ASSETS['bg']
overlay_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
overlay_surf.fill((0, 0, 0, 200)) # Darker overlay for text readability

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

npcs = pygame.sprite.Group()
max_npcs = 20
npc_spawn_time = 1
npc_timer = pygame.time.get_ticks()

star_surf = pygame.Surface((3,3)).convert()
star_surf.fill(pygame.Color("white"))
star_pos = [(random.randint(0,SCREEN_WIDTH),random.randint(0,SCREEN_HEIGHT//2)) for _ in range(50)]

# --- Game State Variables ---
total_nukes = 3
total_score = 0
nukes_per_score = 5
nuke_counter = 0

show_disclaimer = True
game_over = False
game_won = False
winning_nuke_count = 10

# Initialize Score Surface Globally so it exists before the loop runs
score_surf = score_font.render(f"{total_score}", True, pygame.Color("white"))

# --- Buttons ---
restart_btn_rect = pygame.Rect(0, 0, 250, 80)
restart_btn_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 200)

ok_btn_rect = pygame.Rect(0, 0, 250, 80)
ok_btn_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 70)

def reset_game():
	global total_nukes, total_score, nuke_counter, game_over, game_won, score_surf
	total_nukes = 3
	total_score = 0
	nuke_counter = 0
	game_over = False
	game_won = False
	score_surf = score_font.render(f"{total_score}", True, pygame.Color("white"))
	
	nukes.empty()
	npcs.empty()
	jet_rect.center = (SCREEN_WIDTH//2, 50)

def release_nuke():
	global total_nukes, nuke_timer
	if total_nukes > 0:
		nuke_timer = pygame.time.get_ticks()
		new_nuke = Nuke(jet_rect.center, nuke_speed, jet_dir)
		nukes.add(new_nuke)
		total_nukes -= 1

def blit_text_centered(surface, text, font, color, center_point):
	surf = font.render(text, True, color)
	rect = surf.get_rect(center=center_point)
	surface.blit(surf, rect)

def blit_multiline_text(surface, text, pos, font, color):
	words = [word.split(' ') for word in text.splitlines()]
	space = font.size(' ')[0]
	max_width, max_height = surface.get_size()
	max_width -= 100 # Padding
	x, y = pos
	for line in words:
		for word in line:
			word_surface = font.render(word, True, color)
			word_width, word_height = word_surface.get_size()
			if x + word_width >= max_width + 50:
				x = pos[0]
				y += word_height
			surface.blit(word_surface, (x, y))
			x += word_width + space
		x = pos[0]
		y += word_height

def draw_disclaimer():
	screen.blit(overlay_surf, (0,0))
	
	# Header
	blit_text_centered(screen, "DISCLAIMER & SATIRE WARNING", disclaimer_header_font, pygame.Color("yellow"), (SCREEN_WIDTH//2, 100))
	
	# Body Text
	body = (
		"This game is a work of dark humor and satire.\n"
		"It is loosely inspired by historical events but is intended solely for entertainment purposes.\n"
		"The developers do not intend to trivialize tragedy, harm emotions, or offend anyone.\n"
		"If you are sensitive to themes of war or destruction, please exit now.\n"
		"By clicking OK, you acknowledge this is just a game."
	)
	
	blit_multiline_text(screen, body, (50, 150), disclaimer_text_font, pygame.Color("white"))

	# OK Button
	pygame.draw.rect(screen, pygame.Color("white"), ok_btn_rect, border_radius=10)
	blit_text_centered(screen, "OK, I get it", button_font, pygame.Color("black"), ok_btn_rect.center)

def draw_win_panel():
	screen.blit(overlay_surf, (0,0))
	
	# Title
	blit_text_centered(screen, "NUCLEAR DOMINANCE!", game_over_font, pygame.Color("green"), (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 120))
	
	# Subtitle (Score)
	blit_text_centered(screen, f"Civilians Eliminated: {total_score}", your_score_font, pygame.Color("white"), (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
	
	# Restart Button
	pygame.draw.rect(screen, pygame.Color("white"), restart_btn_rect, border_radius=10)
	blit_text_centered(screen, "Play Again", button_font, pygame.Color("black"), restart_btn_rect.center)

def draw_game_over_panel():
	screen.blit(overlay_surf, (0,0))
	
	blit_text_centered(screen, "NUKES EXHAUSTED", game_over_font, pygame.Color("red"), (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
	blit_text_centered(screen, f"Civilians Eliminated: {total_score}", your_score_font, pygame.Color("white"), (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
	
	# Restart Button
	pygame.draw.rect(screen, pygame.Color("white"), restart_btn_rect, border_radius=10)
	blit_text_centered(screen, "Retry", button_font, pygame.Color("black"), restart_btn_rect.center)

running = True
while running:
	
	# 1. Check Global Game States
	if not show_disclaimer and not game_won and not game_over:
		if total_nukes >= winning_nuke_count:
			game_won = True
		elif total_nukes <= 0 and len(nukes) == 0:
			game_over = True

	# 2. Event Handling
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False
			
		elif event.type == pygame.FINGERDOWN:
			touch_x = event.x * SCREEN_WIDTH
			touch_y = event.y * SCREEN_HEIGHT
			
			if show_disclaimer:
				if ok_btn_rect.collidepoint(touch_x, touch_y):
					show_disclaimer = False
			elif game_won or game_over:
				if restart_btn_rect.collidepoint(touch_x, touch_y):
					reset_game()
			else:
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
		
		elif event.type == pygame.MOUSEBUTTONDOWN and on_desktop:
			if show_disclaimer:
				if ok_btn_rect.collidepoint(event.pos):
					show_disclaimer = False
			elif game_won or game_over:
				if restart_btn_rect.collidepoint(event.pos):
					reset_game()
	
	# 3. Keyboard Input
	if on_desktop and not (show_disclaimer or game_won or game_over):
		keys = pygame.key.get_pressed()
		left_touch = keys[pygame.K_LEFT]
		right_touch = keys[pygame.K_RIGHT]
		
		if keys[pygame.K_SPACE]:
			timer = pygame.time.get_ticks() - nuke_timer
			if timer > nuke_cooldown * 1000:
				release_nuke()

	# 4. Game Logic Update
	if not (show_disclaimer or game_won or game_over):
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

	# 5. Drawing
	screen.fill(pygame.Color("black"))
	for pos in star_pos:
		screen.blit(star_surf, pos)
	screen.blit(bg, (0,218))
	
	npcs.draw(screen)
	nukes.draw(screen)
	screen.blit(jetr if jet_dir == 1 else jetl, jet_rect)
	screen.blit(score_surf, (20,20))
	
	display_nukes = min(total_nukes, 20)
	for i in range(display_nukes + 1):
		screen.blit(nuke_sprite,((SCREEN_WIDTH-20)-(i*50),0))
		
	if show_disclaimer:
		draw_disclaimer()
	elif game_won:
		draw_win_panel()
	elif game_over:
		draw_game_over_panel()

	pygame.display.flip()
	clock.tick(FPS)

pygame.quit()
sys.exit()
