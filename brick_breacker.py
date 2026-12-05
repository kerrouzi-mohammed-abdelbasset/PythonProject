import math
import random
import sys

import pygame


WIDTH = 960
HEIGHT = 720
FPS = 120
FIELD = pygame.Rect(34, 104, 892, 578)
PADDLE_Y = 628
BALL_RADIUS = 8
COMBO_WINDOW = 1.65

BACKGROUND = (13, 20, 31)
FIELD_COLOR = (17, 28, 42)
GRID_COLOR = (24, 39, 55)
TEXT = (231, 239, 244)
MUTED = (139, 158, 174)
MINT = (81, 224, 183)
CORAL = (255, 111, 102)
GOLD = (255, 205, 91)
BLUE = (101, 172, 255)


class Ball:
	def __init__(self, x, y, vx, vy):
		self.x = float(x)
		self.y = float(y)
		self.vx = float(vx)
		self.vy = float(vy)

	@property
	def rect(self):
		return pygame.Rect(
			round(self.x - BALL_RADIUS),
			round(self.y - BALL_RADIUS),
			BALL_RADIUS * 2,
			BALL_RADIUS * 2,
		)


class Brick:
	def __init__(self, rect, color, hits=1):
		self.rect = rect
		self.color = color
		self.hits = hits
		self.max_hits = hits


class PowerUp:
	COLORS = {"M": MINT, "W": CORAL, "S": BLUE}
	NAMES = {"M": "MULTIBALL", "W": "WIDE PADDLE", "S": "SLOW BALL"}

	def __init__(self, x, y, kind):
		self.rect = pygame.Rect(x - 13, y - 13, 26, 26)
		self.kind = kind
		self.y = float(y)


class BrickBreaker:
	def __init__(self):
		pygame.init()
		pygame.display.set_caption("BRICK / BREAKER")
		self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
		self.clock = pygame.time.Clock()
		self.font = pygame.font.Font(None, 26)
		self.small_font = pygame.font.Font(None, 19)
		self.large_font = pygame.font.Font(None, 62)
		self.running = True
		self.reset_game()

	def reset_game(self):
		self.score = 0
		self.lives = 3
		self.level = 1
		self.combo = 0
		self.combo_timer = 0.0
		self.balls = []
		self.powerups = []
		self.particles = []
		self.messages = []
		self.paddle_width = 112
		self.paddle = pygame.Rect(WIDTH // 2 - 56, PADDLE_Y, 112, 14)
		self.state = "ready"
		self.make_level()
		self.serve_ball()

	def make_level(self):
		self.bricks = []
		colors = [MINT, BLUE, GOLD, CORAL, (226, 135, 203)]
		columns = 10
		gap = 7
		brick_width = (FIELD.width - 72 - gap * (columns - 1)) // columns
		rows = min(7, 4 + (self.level // 2))
		for row in range(5):
			for column in range(columns):
				x = FIELD.left + 36 + column * (brick_width + gap)
				y = FIELD.top + 58 + row * 30
				hits = 3 if self.level >= 4 and row == 0 else (2 if self.level > 1 and row == 0 and column % 3 == 0 else 1)
				self.bricks.append(
					Brick(
						pygame.Rect(x, y, brick_width, 20),
						colors[(row + self.level - 1) % len(colors)],
						hits,
					)
				)

	def serve_ball(self):
		self.balls = [Ball(self.paddle.centerx, PADDLE_Y - 12, 0, -390)]
		self.state = "ready"

	def start_round(self):
		if self.state == "ready":
			self.state = "playing"
			self.balls[0].vx = random.choice((-1, 1)) * 170

	def handle_event(self, event):
		if event.type == pygame.QUIT:
			self.running = False
		elif event.type == pygame.KEYDOWN:
			if event.key == pygame.K_ESCAPE:
				self.running = False
			elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
				if self.state == "game_over":
					self.reset_game()
					self.start_round()
				elif self.state == "ready":
					self.start_round()
			elif event.key == pygame.K_r and self.state == "game_over":
				self.reset_game()

	def move_paddle(self, dt):
		keys = pygame.key.get_pressed()
		direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(
			keys[pygame.K_LEFT] or keys[pygame.K_a]
		)
		self.paddle.x += direction * 560 * dt
		mouse_x, _ = pygame.mouse.get_pos()
		if pygame.mouse.get_focused() and pygame.mouse.get_pressed()[0]:
			self.paddle.centerx = mouse_x
		self.paddle.clamp_ip(FIELD)
		if self.state == "ready":
			self.balls[0].x = self.paddle.centerx

	def add_particles(self, x, y, color, count=9):
		for _ in range(count):
			angle = random.random() * math.tau
			speed = random.uniform(45, 190)
			self.particles.append(
				[x, y, math.cos(angle) * speed, math.sin(angle) * speed, 0.5, color]
			)

	def add_message(self, text, x, y, color):
		self.messages.append([text, float(x), float(y), 0.95, color])

	def break_brick(self, brick):
		brick.hits -= 1
		if brick.hits > 0:
			brick.color = tuple(max(0, channel - 36) for channel in brick.color)
			self.add_particles(brick.rect.centerx, brick.rect.centery, brick.color, 5)
			return

		self.bricks.remove(brick)
		if self.combo_timer > 0:
			self.combo += 1
		else:
			self.combo = 1
		self.combo_timer = COMBO_WINDOW
		multiplier = min(1 + (self.combo - 1) // 3, 5)
		points = 50 * multiplier
		self.score += points
		self.add_particles(brick.rect.centerx, brick.rect.centery, brick.color)
		if self.combo >= 3:
			self.add_message(f"COMBO x{multiplier}  +{points}", brick.rect.centerx, brick.rect.top, GOLD)
		if random.random() < 0.14:
			kind = random.choices(("M", "W", "S"), weights=(4, 3, 3))[0]
			self.powerups.append(PowerUp(brick.rect.centerx, brick.rect.centery, kind))

	def collide_brick(self, ball, axis):
		rect = ball.rect
		for brick in self.bricks:
			if rect.colliderect(brick.rect):
				self.break_brick(brick)
				if axis == "x":
					ball.vx *= -1
					ball.x += math.copysign(2, ball.vx)
					if abs(ball.vy) < 80 :
						ball.vy = math.copysign(80, ball.vy if ball.vy != 0 else -1)
				else:
					ball.vy *= -1
					ball.y += math.copysign(2, ball.vy)
				return True
		return False

	def update_ball(self, ball, dt):
		ball.x += ball.vx * dt
		if ball.x - BALL_RADIUS <= FIELD.left or ball.x + BALL_RADIUS >= FIELD.right:
			ball.vx *= -1
			ball.x = max(FIELD.left + BALL_RADIUS, min(FIELD.right - BALL_RADIUS, ball.x))
			if abs(ball.vy) < 80:
				ball.vy = math.copysign(80, ball.vy if ball.vy != 0 else -1)
		hit_brick = self.collide_brick(ball, "x")

		ball.y += ball.vy * dt
		if ball.y - BALL_RADIUS <= FIELD.top:
			ball.vy = abs(ball.vy)
			ball.y = FIELD.top + BALL_RADIUS
		if not hit_brick:
			self.collide_brick(ball, "y")

		if ball.vy > 0 and ball.rect.colliderect(self.paddle):
			offset = (ball.x - self.paddle.centerx) / (self.paddle.width / 2)
			angle = max(-1.15, min(1.15, offset * 1.08))
			speed = min(610, math.hypot(ball.vx, ball.vy) * 1.015)
			ball.vx = speed * math.sin(angle)
			ball.vy = -speed * math.cos(angle)
			ball.y = self.paddle.top - BALL_RADIUS - 1
			self.add_particles(ball.x, self.paddle.top, MINT, 4)

	def collect_powerup(self, powerup):
		if powerup.kind == "M":
			source = self.balls[0] if self.balls else Ball(self.paddle.centerx, PADDLE_Y - 20, 0, -390)
			speed = max(390, math.hypot(source.vx, source.vy))
			angle = math.atan2(source.vx, -source.vy)
			self.balls.extend(
				[
					Ball(source.x, source.y, speed * math.sin(angle - 0.43), -speed * math.cos(angle - 0.43)),
					Ball(source.x, source.y, speed * math.sin(angle + 0.43), -speed * math.cos(angle + 0.43)),
				]
			)
			self.add_message("MULTIBALL!", powerup.rect.centerx, powerup.rect.top, MINT)
		elif powerup.kind == "W":
			self.paddle_width = min(184, self.paddle_width + 36)
			self.paddle.width = self.paddle_width
			self.add_message("WIDE PADDLE", powerup.rect.centerx, powerup.rect.top, CORAL)
		else:
			for ball in self.balls:
				ball.vx *= 0.78
				ball.vy *= 0.78
			self.add_message("SLOW BALL", powerup.rect.centerx, powerup.rect.top, BLUE)
		self.add_particles(powerup.rect.centerx, powerup.rect.centery, PowerUp.COLORS[powerup.kind], 15)

	def update(self, dt):
		self.move_paddle(dt)
		if self.combo_timer > 0:
			self.combo_timer = max(0, self.combo_timer - dt)
			if self.combo_timer == 0:
				self.combo = 0

		if self.state == "playing":
			for ball in self.balls[:]:
				self.update_ball(ball, dt)
				if ball.y - BALL_RADIUS > FIELD.bottom:
					self.balls.remove(ball)
			if not self.balls:
				self.lives -= 1
				if self.lives <= 0:
					self.state = "game_over"
				else:
					self.serve_ball()

			for powerup in self.powerups[:]:
				powerup.y += 155 * dt
				powerup.rect.centery = round(powerup.y)
				if powerup.rect.colliderect(self.paddle):
					self.collect_powerup(powerup)
					self.powerups.remove(powerup)
				elif powerup.rect.top > FIELD.bottom:
					self.powerups.remove(powerup)

			if not self.bricks:
				self.level += 1
				self.make_level()
				self.serve_ball()
				self.add_message(f"LEVEL {self.level}", WIDTH // 2, 300, GOLD)

		for particle in self.particles[:]:
			particle[0] += particle[2] * dt
			particle[1] += particle[3] * dt
			particle[3] += 150 * dt
			particle[4] -= dt
			if particle[4] <= 0:
				self.particles.remove(particle)

		for message in self.messages[:]:
			message[2] -= 32 * dt
			message[3] -= dt
			if message[3] <= 0:
				self.messages.remove(message)

	def draw_text(self, text, font, color, position, anchor="topleft"):
		image = font.render(str(text), True, color)
		rect = image.get_rect(**{anchor: position})
		self.screen.blit(image, rect)

	def draw_background(self):
		self.screen.fill(BACKGROUND)
		pygame.draw.rect(self.screen, FIELD_COLOR, FIELD, border_radius=8)
		for x in range(FIELD.left + 20, FIELD.right, 40):
			pygame.draw.line(self.screen, GRID_COLOR, (x, FIELD.top), (x, FIELD.bottom), 1)
		for y in range(FIELD.top + 18, FIELD.bottom, 40):
			pygame.draw.line(self.screen, GRID_COLOR, (FIELD.left, y), (FIELD.right, y), 1)
		pygame.draw.rect(self.screen, (48, 69, 83), FIELD, width=1, border_radius=8)

	def draw_hud(self):
		self.draw_text("BRICK / BREAKER", self.font, TEXT, (36, 28))
		self.draw_text("SCORE", self.small_font, MUTED, (350, 22))
		self.draw_text(f"{self.score:06d}", self.font, TEXT, (350, 43))
		self.draw_text("LEVEL", self.small_font, MUTED, (510, 22))
		self.draw_text(f"{self.level:02d}", self.font, GOLD, (510, 43))
		self.draw_text("LIVES", self.small_font, MUTED, (600, 22))
		for index in range(self.lives):
			x = 610 + index * 20
			pygame.draw.circle(self.screen, CORAL, (x, 55), 5)
		if self.combo >= 2 and self.combo_timer > 0:
			combo_color = GOLD if self.combo >= 5 else MINT
			self.draw_text(f"COMBO  x{self.combo}", self.font, combo_color, (WIDTH - 36, 42), "topright")
			bar = pygame.Rect(WIDTH - 154, 73, 118, 3)
			pygame.draw.rect(self.screen, (41, 58, 71), bar, border_radius=2)
			bar.width = round(118 * self.combo_timer / COMBO_WINDOW)
			pygame.draw.rect(self.screen, combo_color, bar, border_radius=2)

	def draw(self):
		self.draw_background()
		self.draw_hud()

		for brick in self.bricks:
			rect = brick.rect
			pygame.draw.rect(self.screen, brick.color, rect, border_radius=4)
			pygame.draw.rect(self.screen, (255, 255, 255, 55), (rect.x + 3, rect.y + 2, rect.width - 6, 3), border_radius=2)
			if brick.max_hits > 1:
				pygame.draw.circle(self.screen, BACKGROUND, (rect.right - 9, rect.y + 9), 3)

		pygame.draw.rect(self.screen, (42, 68, 80), self.paddle.inflate(6, 4), border_radius=9)
		pygame.draw.rect(self.screen, MINT, self.paddle, border_radius=7)
		pygame.draw.rect(self.screen, (213, 255, 239), (self.paddle.x + 9, self.paddle.y + 3, self.paddle.width - 18, 3), border_radius=2)

		for ball in self.balls:
			pygame.draw.circle(self.screen, (72, 123, 121), (round(ball.x), round(ball.y)), BALL_RADIUS + 5)
			pygame.draw.circle(self.screen, TEXT, (round(ball.x), round(ball.y)), BALL_RADIUS)
			pygame.draw.circle(self.screen, MINT, (round(ball.x - 2), round(ball.y - 2)), 3)

		for powerup in self.powerups:
			color = PowerUp.COLORS[powerup.kind]
			pygame.draw.rect(self.screen, color, powerup.rect, border_radius=7)
			self.draw_text(powerup.kind, self.small_font, BACKGROUND, powerup.rect.center, "center")

		for x, y, _, _, lifetime, color in self.particles:
			radius = max(1, round(3 * lifetime / 0.5))
			pygame.draw.circle(self.screen, color, (round(x), round(y)), radius)

		for text, x, y, lifetime, color in self.messages:
			self.draw_text(text, self.small_font, color, (round(x), round(y)), "center")

		if self.state in ("ready", "game_over"):
			overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
			overlay.fill((5, 10, 17, 172))
			self.screen.blit(overlay, (0, 0))
			if self.state == "ready":
				title, prompt = "READY?", "SPACE  /  CLICK TO LAUNCH"
			else:
				title, prompt = "GAME OVER", "SPACE TO PLAY AGAIN"
			self.draw_text(title, self.large_font, TEXT, (WIDTH // 2, HEIGHT // 2 - 28), "center")
			self.draw_text(prompt, self.font, MINT, (WIDTH // 2, HEIGHT // 2 + 28), "center")
			if self.state == "ready":
				self.draw_text("A / D OR ARROWS TO MOVE", self.small_font, MUTED, (WIDTH // 2, HEIGHT // 2 + 63), "center")

		pygame.display.flip()

	def run(self):
		while self.running:
			dt = min(self.clock.tick(FPS) / 1000, 1 / 30)
			for event in pygame.event.get():
				self.handle_event(event)
			if pygame.mouse.get_pressed()[0] and self.state == "ready":
				self.start_round()
			self.update(dt)
			self.draw()
		pygame.quit()
		return 0


if __name__ == "__main__":
	try:
		sys.exit(BrickBreaker().run())
	except pygame.error as error:
		pygame.quit()
		print(f"Could not start Brick Breaker: {error}", file=sys.stderr)
		sys.exit(1)
