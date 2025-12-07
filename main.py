import pygame
import sys
import random
from pathlib import Path

pygame.init()
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shadow Runner")
clock = pygame.time.Clock()

ASSETS = Path("assets")

# -------------------------
# LOAD SIMPLE ASSETS (fixed names)
# -------------------------
def load_image(path, size=None):
    try:
        img = pygame.image.load(path).convert_alpha()
        if size:
            img = pygame.transform.smoothscale(img, size)
        return img
    except Exception:
        return None

menu_bg = load_image(ASSETS / "menu_bg.png", (WIDTH, HEIGHT)) or pygame.Surface((WIDTH, HEIGHT))
bg = load_image(ASSETS / "bg.png", (WIDTH * 2, HEIGHT)) or pygame.Surface((WIDTH * 2, HEIGHT))

# ground: if missing, create a default ground surface (dark strip with simple tiles)
ground_img = load_image(ASSETS / "ground.png", (WIDTH, 120))
if not ground_img:
    ground_img = pygame.Surface((WIDTH, 120))
    ground_img.fill((30, 30, 30))
    # simple tile pattern
    for x in range(0, WIDTH, 40):
        pygame.draw.rect(ground_img, (40, 40, 40), (x, 80, 32, 32))
        pygame.draw.line(ground_img, (20,20,20), (x, 80), (x+32, 80), 2)

# player frames
def load_player_frames():
    frames = []
    for i in range(1,5):
        p = load_image(ASSETS / f"player_{i}.png", (76,76))
        if p: frames.append(p)
    if not frames:
        # fallback single placeholder
        surf = pygame.Surface((76,76), pygame.SRCALPHA)
        pygame.draw.polygon(surf, (40,120,100), [(8,70),(38,6),(68,70)])
        frames = [surf]
    return frames

player_frames = load_player_frames()
enemy_img = load_image(ASSETS / "enemy.png", (72,64)) or pygame.Surface((72,64))
shuriken_img = load_image(ASSETS / "shuriken.png", (24,24)) or pygame.Surface((24,24))

# sounds (optional — will raise if missing, so guard)
def load_sound_safe(p):
    try:
        return pygame.mixer.Sound(str(p))
    except Exception:
        return None

shoot_snd = load_sound_safe(ASSETS / "shoot.wav")
hit_snd = load_sound_safe(ASSETS / "hit.wav")
slash_snd = load_sound_safe(ASSETS / "slash.wav")
whoosh_snd = load_sound_safe(ASSETS / "whoosh.wav")

# music helpers (will try to load given filenames)
def play_menu_music():
    try:
        pygame.mixer.music.load(str(ASSETS / "music.ogg.wav"))
        pygame.mixer.music.set_volume(0.6)
        pygame.mixer.music.play(-1)
    except Exception:
        pass

def play_game_music():
    try:
        pygame.mixer.music.load(str(ASSETS / "music_loop.wav"))
        pygame.mixer.music.set_volume(0.6)
        pygame.mixer.music.play(-1)
    except Exception:
        pass

def stop_music():
    try:
        pygame.mixer.music.stop()
    except:
        pass

# -------------------------
# GAME CLASSES (simple)
# -------------------------
class Player:
    def __init__(self):
        self.frames = player_frames
        self.frame = 0.0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(midbottom=(160, HEIGHT - 120))
        self.vy = 0
        self.on_ground = True
        self.facing = 1
        self.shoot_cd = 0
        self.atk_cd = 0
        self.health = 5

    def update(self, keys):
        dx = 0
        if keys[pygame.K_a]: dx = -5; self.facing = -1
        if keys[pygame.K_d]: dx = 5; self.facing = 1
        self.rect.x += dx

        if not self.on_ground:
            self.vy += 1
            self.rect.y += self.vy
            if self.rect.bottom >= HEIGHT - 120:
                self.rect.bottom = HEIGHT - 120
                self.on_ground = True
                self.vy = 0

        self.frame += 0.2
        if self.frame >= len(self.frames): self.frame = 0
        img = self.frames[int(self.frame)]
        self.image = img if self.facing == 1 else pygame.transform.flip(img, True, False)

        if self.shoot_cd > 0: self.shoot_cd -= 1
        if self.atk_cd > 0: self.atk_cd -= 1

    def jump(self):
        if self.on_ground:
            self.vy = -16
            self.on_ground = False
            if whoosh_snd: whoosh_snd.play()

    def shoot(self):
        if self.shoot_cd == 0:
            self.shoot_cd = 15
            if shoot_snd: shoot_snd.play()
            vel = 18 if self.facing == 1 else -18
            x = self.rect.centerx + (40 * self.facing)
            y = self.rect.centery
            return Bullet(x, y, vel)
        return None

    def attack(self):
        if self.atk_cd == 0:
            self.atk_cd = 20
            if slash_snd: slash_snd.play()
            # attack rect in front
            rx = self.rect.centerx + (60 * self.facing)
            ry = self.rect.centery - 20
            return pygame.Rect(rx - 30, ry - 20, 60, 40)
        return None

class Enemy:
    def __init__(self, x, speed):
        self.image = enemy_img
        self.rect = self.image.get_rect(midbottom=(x, HEIGHT - 120))
        self.speed = speed
        self.hp = 2

    def update(self):
        self.rect.x -= self.speed

class Bullet:
    def __init__(self, x, y, vel):
        self.image = shuriken_img
        self.rect = self.image.get_rect(center=(x, y))
        self.vel = vel

    def update(self):
        self.rect.x += self.vel

# -------------------------
# MENU
# -------------------------
def menu():
    play_menu_music()
    difficulty = 2
    font = pygame.font.Font(None, 42)
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_1: difficulty = 1
                if e.key == pygame.K_2: difficulty = 2
                if e.key == pygame.K_3: difficulty = 3
                if e.key == pygame.K_SPACE:
                    stop_music()
                    return difficulty

        screen.blit(menu_bg, (0, 0))
        title = font.render("Shadow Runner", True, (255,255,255))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        txt = font.render("1 Easy  2 Normal  3 Hard  |  SPACE to start", True, (255,255,255))
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, 220))
        pygame.display.flip()
        clock.tick(60)

# -------------------------
# GAME LOOP (simple, difficulty applied)
# -------------------------
def game_loop(difficulty):
    play_game_music()

    # difficulty config
    if difficulty == 1:
        enemy_speed_range = (2, 3)
        spawn_time = 90
        damage = 1
        bg_speed = 2
    elif difficulty == 2:
        enemy_speed_range = (3, 5)
        spawn_time = 60
        damage = 2
        bg_speed = 3
    else:
        enemy_speed_range = (5, 7)
        spawn_time = 38
        damage = 3
        bg_speed = 4

    player = Player()
    enemies = []
    bullets = []
    score = 0
    spawn_counter = 0
    bg_x = 0

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_w:
                    player.jump()
                if e.key == pygame.K_j:
                    atk = player.attack()
                    if atk:
                        for en in enemies[:]:
                            if atk.colliderect(en.rect):
                                en.hp -= 2
                                if en.hp <= 0:
                                    enemies.remove(en)
                                    score += 100
                                    if hit_snd: hit_snd.play()
                if e.key == pygame.K_SPACE:
                    b = player.shoot()
                    if b:
                        bullets.append(b)

        keys = pygame.key.get_pressed()
        player.update(keys)

        # spawn enemies
        spawn_counter += 1
        if spawn_counter >= spawn_time:
            spawn_counter = 0
            spd = random.randint(enemy_speed_range[0], enemy_speed_range[1])
            enemies.append(Enemy(WIDTH + 40, spd))

        # update bullets and enemies
        for b in bullets[:]:
            b.update()
            if b.rect.right < 0 or b.rect.left > WIDTH:
                bullets.remove(b)
            else:
                for en in enemies[:]:
                    if b.rect.colliderect(en.rect):
                        en.hp -= 1
                        if b in bullets: bullets.remove(b)
                        if en.hp <= 0:
                            enemies.remove(en)
                            score += 100
                            if hit_snd: hit_snd.play()
                        break

        for en in enemies[:]:
            en.update()
            if en.rect.right < 0:
                enemies.remove(en)
            elif en.rect.colliderect(player.rect):
                enemies.remove(en)
                player.health -= damage
                if hit_snd: hit_snd.play()
                if player.health <= 0:
                    stop_music()
                    return score

        # background scroll (city animated)
        bg_x -= bg_speed
        if bg_x <= - (bg.get_width() // 1):
            bg_x = 0

        # draw
        screen.blit(bg, (bg_x, 0))
        screen.blit(bg, (bg_x + bg.get_width()//2, 0))  # second tile (bg is WIDTH*2)
        screen.blit(ground_img, (0, HEIGHT - 120))

        for en in enemies:
            screen.blit(en.image, en.rect)
        for b in bullets:
            screen.blit(b.image, b.rect)

        screen.blit(player.image, player.rect)

        # HUD simple
        font = pygame.font.Font(None, 28)
        scr = font.render(f"SCORE: {score}", True, (255,255,255))
        hp = font.render(f"HP: {player.health}", True, (255,255,255))
        screen.blit(scr, (12, 12))
        screen.blit(hp, (12, 36))

        pygame.display.flip()
        clock.tick(60)

# -------------------------
# MAIN
# -------------------------
if __name__ == "__main__":
    while True:
        diff = menu()
        final_score = game_loop(diff)
        # simple game over
        over_font = pygame.font.Font(None, 64)
        small = pygame.font.Font(None, 32)
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    break
            screen.fill((0,0,0))
            msg = over_font.render("GAME OVER", True, (255,100,100))
            sc = small.render(f"SCORE: {final_score} - Press any key", True, (255,255,255))
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2, 180))
            screen.blit(sc, (WIDTH//2 - sc.get_width()//2, 260))
            pygame.display.flip()
            clock.tick(30)
            # wait for any key to return to menu
            keys = pygame.key.get_pressed()
            if any(keys):
                break
