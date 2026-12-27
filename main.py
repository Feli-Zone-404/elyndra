"""ELYNDRA - single file version (desktop + Pygbag web)."""
import asyncio
import json
import math
import sys
from pathlib import Path
import pygame


# ===== settings.py =====
"""Central configuration. Keep tunable game values here."""
WIDTH, HEIGHT = 1280, 720
FPS = 60
TITLE = "ELYNDRA — Beyond the Forgotten Worlds"
VERSION = "0.3.0"
GROUND_Y = 620
GRAVITY = 1850.0
PLAYER_SPEED = 330.0
PLAYER_ACCEL = 1900.0
JUMP_SPEED = 690.0
MAX_HEALTH = 5
SAVE_FILE = "savegame.json"


# ===== core/camera.py =====
class Camera:
    """Smooth horizontal camera with world-bound clamping."""
    def __init__(self, screen_width):
        self.x = 0.0
        self.screen_width = screen_width

    def update(self, target_x, world_width, dt):
        desired = target_x - self.screen_width * 0.42
        desired = max(0, min(desired, max(0, world_width - self.screen_width)))
        blend = min(1.0, dt * 5.5)
        self.x += (desired - self.x) * blend

    def apply(self, rect):
        return rect.move(-int(self.x), 0)


# ===== graphics/art.py =====
"""Small hand-authored pixel-art style sprites generated at runtime."""

def hero_surface(frame=0, attacking=False):
    key = (frame % 4, attacking)
    if key not in _hero_cache:
        _hero_cache[key] = _make_hero(*key)
    return _hero_cache[key]

_hero_cache = {}

def _make_hero(frame, attacking):
    s = pygame.Surface((48, 62), pygame.SRCALPHA)
    bob = [0, -1, 0, 1][frame % 4]
    # short cloak
    pygame.draw.polygon(s, (93, 48, 132), [(13, 25+bob), (5, 50+bob), (23, 45+bob), (31, 51+bob), (33, 25+bob)])
    pygame.draw.polygon(s, (135, 79, 177), [(13, 27+bob), (9, 45+bob), (20, 42+bob)])
    # legs and boots
    pygame.draw.rect(s, (42, 48, 75), (14, 43+bob, 8, 12))
    pygame.draw.rect(s, (42, 48, 75), (25, 43+bob, 8, 12))
    pygame.draw.rect(s, (30, 34, 49), (11, 53+bob, 13, 6))
    pygame.draw.rect(s, (30, 34, 49), (24, 53+bob, 13, 6))
    # tunic
    pygame.draw.polygon(s, (44, 119, 111), [(14, 24+bob), (31, 24+bob), (35, 46+bob), (11, 46+bob)])
    pygame.draw.rect(s, (218, 174, 89), (14, 35+bob, 20, 4))
    # arm + energy bracer
    pygame.draw.rect(s, (214, 157, 116), (8, 29+bob, 7, 14))
    pygame.draw.rect(s, (68, 206, 195), (8, 39+bob, 7, 5))
    pygame.draw.rect(s, (214, 157, 116), (32, 29+bob, 7, 14))
    # head, hair and face
    pygame.draw.rect(s, (226, 178, 139), (14, 7+bob, 20, 20))
    pygame.draw.polygon(s, (48, 37, 49), [(12, 14+bob), (14, 5+bob), (24, 2+bob), (35, 8+bob), (34, 17+bob), (29, 12+bob), (19, 13+bob)])
    pygame.draw.rect(s, (248, 218, 171), (28, 17+bob, 3, 3))
    pygame.draw.rect(s, (49, 57, 72), (29, 18+bob, 1, 2))
    # headband jewel
    pygame.draw.rect(s, (69, 224, 211), (22, 8+bob, 5, 3))
    if attacking:
        pygame.draw.line(s, (130, 244, 224), (38, 35), (47, 22), 3)
        pygame.draw.circle(s, (199, 255, 235), (46, 22), 4)
    return s

def enemy_surface(kind, frame=0):
    w, h = (42, 30) if kind != "flyer" else (42, 28)
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    wob = frame % 2
    if kind == "hopper":
        pygame.draw.ellipse(s, (221, 130, 73), (5, 6+wob, 32, 22))
        pygame.draw.circle(s, (246, 202, 112), (28, 13+wob), 4)
        pygame.draw.rect(s, (92, 63, 54), (8, 24, 8, 5))
        pygame.draw.rect(s, (92, 63, 54), (27, 24, 8, 5))
    elif kind == "flyer":
        pygame.draw.polygon(s, (135, 109, 199), [(20, 5+wob), (2, 0), (10, 14), (1, 22), (21, 17), (40, 22), (31, 13), (40, 1)])
        pygame.draw.circle(s, (238, 220, 160), (22, 12), 4)
    elif kind == "turret":
        pygame.draw.rect(s, (89, 143, 102), (6, 8, 30, 20))
        pygame.draw.circle(s, (179, 214, 113), (21, 9, ), 10)
        pygame.draw.circle(s, (42, 66, 53), (25, 9), 3)
        pygame.draw.rect(s, (56, 95, 74), (2, 25, 38, 5))
    else:
        pygame.draw.ellipse(s, (73, 132, 89), (4, 8, 34, 19))
        pygame.draw.circle(s, (183, 219, 122), (28, 13), 4)
        pygame.draw.rect(s, (48, 82, 59), (10, 23, 5, 6))
        pygame.draw.rect(s, (48, 82, 59), (28, 23, 5, 6))
    return s

def boss_surface(frame=0):
    s = pygame.Surface((112, 104), pygame.SRCALPHA)
    pulse = frame % 3
    pygame.draw.polygon(s, (75, 111, 67), [(15, 42), (2, 14), (28, 29), (45, 5), (57, 28), (85, 7), (80, 36), (105, 19), (93, 67), (18, 72)])
    pygame.draw.ellipse(s, (105, 151, 78), (15, 31, 82, 65))
    pygame.draw.polygon(s, (57, 89, 57), [(22, 50), (5, 88), (32, 75), (48, 96), (62, 73), (88, 91), (97, 52)])
    pygame.draw.circle(s, (245, 204, 104), (43, 53), 6)
    pygame.draw.circle(s, (245, 204, 104), (73, 53), 6)
    pygame.draw.circle(s, (255, 245, 185), (43, 53), 2+pulse)
    pygame.draw.circle(s, (255, 245, 185), (73, 53), 2+pulse)
    return s


# ===== graphics/scenery.py =====
# sky top, sky bottom, hills, ground, grass, weather
THEMES = {
 "dawn":   ((62,72,128),(244,166,128),(92,88,118),(70,82,66),(150,184,96),(255,230,170)),
 "forest": ((16,48,62),(70,128,100),(28,80,66),(48,75,57),(118,164,84),(150,220,110)),
 "rain":   ((28,40,60),(84,112,136),(42,70,88),(54,70,80),(100,150,150),(170,200,235)),
 "dusk":   ((48,30,70),(214,108,96),(82,50,80),(92,66,62),(178,128,88),(240,170,110)),
 "night":  ((6,10,30),(34,48,84),(18,30,54),(40,48,66),(92,112,140),(160,250,200)),
 "ember":  ((30,8,14),(156,58,34),(72,26,28),(60,36,34),(190,90,48),(255,140,60)),
 "snow":   ((70,104,148),(196,220,236),(120,150,182),(108,128,158),(232,244,252),(255,255,255)),
 "blood":  ((14,4,20),(110,24,52),(46,14,38),(46,30,44),(150,54,72),(230,80,100)),
}
_skies = {}

def draw_background(sf, name, cam):
    top, bottom, hill, *_, dot = THEMES[name]
    if name not in _skies:
        strip = pygame.Surface((1, HEIGHT))
        for y in range(HEIGHT):
            strip.set_at((0, y), [int(a+(b-a)*y/HEIGHT) for a, b in zip(top, bottom)])
        _skies[name] = pygame.transform.scale(strip, (WIDTH, HEIGHT)).convert()
    sf.blit(_skies[name], (0, 0))
    for r in (74, 60, 46):
        col = [int(a+(255-a)*(80-r)/40) for a in bottom]
        pygame.draw.circle(sf, col, (1040, 190), r)
    for k, (depth, base, step) in enumerate([(0.2, 500, 260), (0.45, 590, 180)]):
        col = [int(h*(1-k*0.18)) for h in hill]
        off = int(cam*depth)
        for i in range(off//step-1, (off+WIDTH)//step+2):
            x = i*step-off
            pygame.draw.polygon(sf, col, [(x-30, base), (x+step//2, base-110-(i*37) % 60), (x+step+30, base)])
        pygame.draw.rect(sf, col, (0, base-1, WIDTH, HEIGHT-base+1))
    t = pygame.time.get_ticks()/1000
    speed = {"rain": 620, "snow": 70, "ember": -60}.get(name, 18)
    for i in range(24):
        x = (i*197 + math.sin(t+i)*20 - cam*0.2) % WIDTH
        y = (i*113 + t*speed) % HEIGHT
        if name == "rain": pygame.draw.line(sf, dot, (x, y), (x-4, y+16), 1)
        else: pygame.draw.circle(sf, dot, (int(x), int(y)), 1+i % 3)


# ===== worlds/greenoria/levels.py =====
"""8 levels built from 620px sections; each level has its own obstacle and theme."""
S = 620
def build(name, theme, kind, n, enemies, hint):
    lv = dict(name=name, theme=theme, hint=hint, width=n*S, platforms=[], crystals=[], enemies=[],
              spikes=[], movers=[], crumbles=[], saws=[], vents=[], springs=[], icicles=[],
              ice=kind == "ice", boss=kind == "boss", exit=(n*S-120, 550, 48, 70))
    for i in range(n):
        x, mid = i*S, 0 < i < n-1
        gap = {"move": 300, "crumble": 300, "boss": 0}.get(kind, 130) if mid else 0
        lv["platforms"].append((x, 620, S-gap, 100))
        lv["crystals"] += [(x+270, 470), (x+S-max(gap, 120)//2, 480)]
        if not mid: continue
        if i % 2 == 0 and kind not in ("move", "crumble"):
            lv["platforms"].append((x+170, 495, 150, 22))
        if enemies: lv["enemies"].append((enemies[i % len(enemies)], x+120, 320 if enemies[i % len(enemies)] == "flyer" else 580))
        if kind == "spikes": lv["spikes"].append((x+320, 602, 80, 18))
        if kind == "move": lv["movers"].append((x+415, 620, 110, 80, 1.3+i*0.08, i))
        if kind == "crumble": lv["crumbles"] += [(x+370, 570, 80, 20), (x+500, 550, 80, 20)]
        if kind == "saw": lv["saws"].append((x+340, 598, 90, 2.0+i*0.1, i))
        if kind in ("fire", "boss") and i % (2 if kind == "boss" else 1) == 0: lv["vents"].append((x+330, i*0.7))
        if kind == "ice":
            lv["springs"].append((x+430, 606, 40, 14))
            lv["icicles"].append((x+250, 180))
    return lv

LEVELS = [
    build("Whispering Path", "dawn", "plain", 5, ["crawler"], "Learn to move and jump"),
    build("Thornfield", "forest", "spikes", 6, ["crawler", "hopper"], "Jump over the thorns"),
    build("Drifting Falls", "rain", "move", 6, ["flyer"], "Ride the floating stones"),
    build("Crumbling Ruins", "dusk", "crumble", 6, ["flyer", "crawler"], "Do not stand still"),
    build("Sawmill Deep", "night", "saw", 7, ["hopper", "turret"], "Time your jumps over the blades"),
    build("Ember Hollow", "ember", "fire", 7, ["crawler", "turret"], "Wait for the flames to fade"),
    build("Frost Peak", "snow", "ice", 7, ["hopper", "crawler"], "Slippery ice and falling icicles"),
    build("Thorn King's Grove", "blood", "boss", 4, [], "Defeat the Thorn King"),
]


# ===== worlds/greenoria/obstacles.py =====
class Hazards:
    def __init__(self, lv):
        self.t = 0.0
        self.spikes = [pygame.Rect(*s) for s in lv["spikes"]]
        self.springs = [pygame.Rect(*s) for s in lv["springs"]]
        self.movers = [[pygame.Rect(x-w//2, y, w, 22), x, amp, spd, ph, 0] for x, y, w, amp, spd, ph in lv["movers"]]
        self.crumbles = [[pygame.Rect(*c), None] for c in lv["crumbles"]]
        self.saws = [[x, y, amp, spd, ph] for x, y, amp, spd, ph in lv["saws"]]
        self.vents = lv["vents"]
        self.icicles = [[float(x), float(y), 0.0, False] for x, y in lv["icicles"]]

    def solids(self):
        return [m[0] for m in self.movers] + [c[0] for c in self.crumbles if c[1] is None or c[1] > 0]

    def saw_pos(self, s):
        return s[0] + math.sin(self.t*s[3]+s[4])*s[2], s[1]

    def flame(self, phase):
        return (self.t+phase) % 2.8

    def move(self, dt, player):
        self.t += dt
        for m in self.movers:
            r = m[0]
            old = r.x
            standing = abs(player.rect.bottom-r.top) <= 1 and player.rect.right > r.left and player.rect.left < r.right
            r.x = round(m[1] - r.w/2 + math.sin(self.t*m[3]+m[4])*m[2])
            if standing:
                player.pos.x += r.x-old
                player.rect.x = round(player.pos.x)
        for c in self.crumbles:
            r = c[0]
            if c[1] is None:
                if abs(player.rect.bottom-r.top) <= 1 and player.rect.right > r.left and player.rect.left < r.right:
                    c[1] = 0.6
            else:
                c[1] -= dt
                if c[1] < -2.5 and not r.colliderect(player.rect): c[1] = None

    def interact(self, dt, player):
        p = player.rect
        for s in self.spikes:
            if p.colliderect(s): player.take_damage(1)
        for s in self.springs:
            if p.colliderect(s) and player.vel.y >= 0: player.vel.y = -950
        for s in self.saws:
            x, y = self.saw_pos(s)
            if p.colliderect(pygame.Rect(int(x)-18, int(y)-18, 36, 36)): player.take_damage(1)
        for x, phase in self.vents:
            if self.flame(phase) > 1.7 and p.colliderect(pygame.Rect(x, 490, 44, 130)): player.take_damage(1)
        for i in self.icicles:
            if not i[3] and abs(p.centerx-i[0]) < 90: i[3] = True
            if i[3]:
                i[2] += 900*dt
                i[1] += i[2]*dt
                if p.colliderect(pygame.Rect(int(i[0])-8, int(i[1]), 16, 34)): player.take_damage(1)
                if i[1] > 760: i[:] = [i[0], 180.0, 0.0, False]

    def draw(self, sf, cam):
        cam = int(cam)
        for s in self.spikes:
            for x in range(s.x, s.right, 16):
                pygame.draw.polygon(sf, (214, 222, 190), [(x-cam, s.bottom), (x+8-cam, s.top), (x+16-cam, s.bottom)])
        for m in self.movers:
            r = m[0].move(-cam, 0)
            pygame.draw.rect(sf, (92, 120, 140), r, border_radius=10)
            pygame.draw.rect(sf, (130, 240, 225), (r.x+8, r.y+3, r.w-16, 4), border_radius=2)
        for r, left in self.crumbles:
            if left is None or left > 0:
                shake = 0 if left is None else int(math.sin(self.t*60)*3)
                d = r.move(shake-cam, 0)
                pygame.draw.rect(sf, (150, 118, 86), d, border_radius=5)
                pygame.draw.line(sf, (70, 52, 40), (d.x+25, d.y), (d.x+40, d.bottom), 3)
        for s in self.saws:
            x, y = self.saw_pos(s)
            c = (int(x)-cam, int(y))
            for k in range(10):
                a = self.t*9 + k*math.tau/10
                pygame.draw.line(sf, (225, 230, 235), c, (c[0]+math.cos(a)*28, c[1]+math.sin(a)*28), 5)
            pygame.draw.circle(sf, (150, 158, 168), c, 19)
            pygame.draw.circle(sf, (190, 70, 70), c, 6)
        for x, phase in self.vents:
            f, dx = self.flame(phase), x-cam
            pygame.draw.rect(sf, (255, 150, 60) if f > 1.1 else (80, 60, 60), (dx, 612, 44, 8))
            if f > 1.7:
                for k, col in enumerate([(230, 80, 40), (255, 150, 50), (255, 225, 120)]):
                    w = 22-k*6
                    h = 130-k*32 + math.sin(self.t*25+k)*8
                    pygame.draw.polygon(sf, col, [(dx+22-w, 614), (dx+22, 614-h), (dx+22+w, 614)])
        for s in self.springs:
            d = s.move(-cam, 0)
            pygame.draw.rect(sf, (240, 190, 70), (d.x, d.y, d.w, 6), border_radius=3)
            pygame.draw.lines(sf, (200, 200, 210), False, [(d.x+8, d.y+6), (d.x+32, d.y+9), (d.x+8, d.y+12), (d.x+32, d.bottom)], 2)
        for x, y, _, _ in self.icicles:
            pygame.draw.polygon(sf, (200, 240, 255), [(x-9-cam, y), (x+9-cam, y), (x-cam, y+36)])


# ===== enemies/enemy.py =====
class Enemy:
    def __init__(self, kind, x, y):
        self.kind = kind
        self.rect = pygame.Rect(x, y, 38 if kind != "flyer" else 40, 30)
        self.start_x = x
        self.start_y = y
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2()
        self.health = 2 if kind in ("crawler", "hopper") else 3
        self.alive = True
        self.time = 0.0
        self.direction = 1
        self.cooldown = 1.0
        self.hit_flash = 0.0

    def update(self, dt, player, platforms, projectiles):
        self.time += dt
        self.hit_flash = max(0, self.hit_flash-dt)
        self.cooldown -= dt
        if self.kind == "flyer":
            self.pos.y = self.start_y + __import__("math").sin(self.time * 2.2) * 25
            self.pos.x += self.direction * 80 * dt
            if abs(self.pos.x-self.start_x) > 120: self.direction *= -1
            self.rect.topleft = (round(self.pos.x), round(self.pos.y))
        elif self.kind == "turret":
            if self.cooldown <= 0 and abs(player.rect.centerx-self.rect.centerx) < 520:
                direction = 1 if player.rect.centerx > self.rect.centerx else -1
                projectiles.append({"x": float(self.rect.centerx + direction*12), "y": float(self.rect.centery), "vx": float(direction*360), "vy": 0.0})
                self.cooldown = 2.0
        else:
            if abs(player.rect.centerx-self.rect.centerx) < 280:
                self.direction = 1 if player.rect.centerx > self.rect.centerx else -1
            speed = 80 if self.kind == "crawler" else 110
            self.pos.x += self.direction * speed * dt
            if abs(self.pos.x-self.start_x) > 135: self.direction *= -1
            self.rect.x = round(self.pos.x)
            self.vel.y += 1500*dt
            self.pos.y += self.vel.y*dt
            self.rect.y = round(self.pos.y)
            for p in platforms:
                if self.rect.colliderect(p):
                    if self.vel.y > 0:
                        self.rect.bottom = p.top
                        self.pos.y = self.rect.y
                        self.vel.y = 0
            if self.kind == "hopper" and self.vel.y == 0 and self.time % 2.4 < dt:
                self.vel.y = -430
        if self.rect.colliderect(player.rect):
            player.take_damage(1)

    def start_y_wave(self):
        return self.pos.y + (self.start_y - self.pos.y) * 0.0 if hasattr(self, "start_y") else 300

    def hit(self):
        self.health -= 1
        self.hit_flash = 0.12
        if self.health <= 0: self.alive = False

    def draw(self, surface, camera_x):
        sprite = enemy_surface(self.kind, int(self.time*7))
        if self.direction < 0: sprite = pygame.transform.flip(sprite, True, False)
        if self.hit_flash > 0: sprite.fill((100, 50, 50, 0), special_flags=pygame.BLEND_RGBA_ADD)
        surface.blit(sprite, (self.rect.x-int(camera_x)-2, self.rect.y-3))

class ThornKing:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 100, 92)
        self.health = 12
        self.max_health = 12
        self.alive = True
        self.time = 0
        self.cooldown = 1.2
        self.direction = -1

    def update(self, dt, player, platforms, projectiles):
        self.time += dt
        self.cooldown -= dt
        self.direction = -1 if player.rect.centerx < self.rect.centerx else 1
        if self.cooldown <= 0:
            # Telegraph then launch a slow thorn orb toward the hero.
            dx = -1 if self.direction < 0 else 1
            projectiles.append({"x": float(self.rect.centerx + dx*35), "y": float(self.rect.centery), "vx": float(dx*290), "vy": -70.0})
            self.cooldown = 1.7

    def hit(self):
        self.health -= 1
        if self.health <= 0: self.alive = False

    def draw(self, surface, camera_x):
        surface.blit(boss_surface(int(self.time*5)), (self.rect.x-int(camera_x)-6, self.rect.y-6))


# ===== player/player.py =====
class Player:
    def __init__(self, x, y, has_sky_jump=False):
        self.rect = pygame.Rect(x, y, 34, 54)
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2()
        self.health = MAX_HEALTH
        self.max_health = MAX_HEALTH
        self.facing = 1
        self.on_ground = False
        self.jumps_left = 2 if has_sky_jump else 1
        self.has_sky_jump = has_sky_jump
        self.attack_timer = 0.0
        self.attack_cooldown = 0.0
        self.invuln = 0.0
        self.anim_time = 0.0
        self.dead = False
        self.spawn = (x, y)
        self.slip = False

    def unlock_sky_jump(self):
        self.has_sky_jump = True

    def update(self, dt, keys, platforms, touch_direction=0):
        self.anim_time += dt
        self.attack_timer = max(0, self.attack_timer - dt)
        self.attack_cooldown = max(0, self.attack_cooldown - dt)
        self.invuln = max(0, self.invuln - dt)
        direction = max(-1, min(1, int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT]) + touch_direction))
        target = direction * PLAYER_SPEED
        if direction:
            self.facing = direction
        accel = PLAYER_ACCEL * dt * (0.4 if self.slip else 1)
        if self.vel.x < target:
            self.vel.x = min(target, self.vel.x + accel)
        elif self.vel.x > target:
            self.vel.x = max(target, self.vel.x - accel)
        if direction == 0:
            self.vel.x *= max(0, 1 - (1.5 if self.slip else 8) * dt)

        self.vel.y += GRAVITY * dt
        if self.vel.y > 1050:
            self.vel.y = 1050
        self.pos.x += self.vel.x * dt
        self.rect.x = round(self.pos.x)
        self._collide(platforms, "x")
        self.pos.y += self.vel.y * dt
        self.rect.y = round(self.pos.y)
        self.on_ground = False
        self._collide(platforms, "y")
        if self.rect.top > 900:
            self.take_damage(1, force=True)
            self.pos.update(self.spawn)
            self.vel.update(0, 0)

    def _collide(self, platforms, axis):
        for p in platforms:
            if self.rect.colliderect(p):
                if axis == "x":
                    if self.vel.x > 0: self.rect.right = p.left
                    elif self.vel.x < 0: self.rect.left = p.right
                    self.pos.x = self.rect.x
                    self.vel.x = 0
                else:
                    if self.vel.y > 0:
                        self.rect.bottom = p.top
                        self.on_ground = True
                        self.jumps_left = 2 if self.has_sky_jump else 1
                    elif self.vel.y < 0:
                        self.rect.top = p.bottom
                    self.pos.y = self.rect.y
                    self.vel.y = 0

    def jump(self):
        if self.jumps_left > 0:
            self.vel.y = -JUMP_SPEED if self.jumps_left == (2 if self.has_sky_jump else 1) else -JUMP_SPEED * 0.88
            self.jumps_left -= 1
            return True
        return False

    def attack(self):
        if self.attack_cooldown <= 0:
            self.attack_timer = 0.19
            self.attack_cooldown = 0.34
            return True
        return False

    def attack_rect(self):
        if self.facing > 0:
            return pygame.Rect(self.rect.right - 2, self.rect.y + 13, 42, 30)
        return pygame.Rect(self.rect.left - 40, self.rect.y + 13, 42, 30)

    def take_damage(self, amount=1, force=False):
        if self.invuln > 0 and not force:
            return False
        self.health -= amount
        self.invuln = 0.9
        self.vel.y = -320
        self.vel.x = -self.facing * 180
        if self.health <= 0:
            self.dead = True
        return True

    def draw(self, surface, camera_x):
        frame = int(self.anim_time * (11 if abs(self.vel.x) > 30 else 4))
        sprite = hero_surface(frame, self.attack_timer > 0)
        if self.facing < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        if self.invuln > 0 and int(self.invuln * 14) % 2 == 0:
            return
        surface.blit(sprite, (self.rect.x - int(camera_x) - 7, self.rect.y - 5))


# ===== ui/hud.py =====
_fonts = {}

def draw_text(surface, text, size, color, x, y, font=None):
    font = font or _fonts.get(size) or _fonts.setdefault(size, pygame.font.Font(None, size))
    image = font.render(str(text), True, color)
    surface.blit(image, (x, y))
    return image.get_rect(topleft=(x, y))

def draw_hud(surface, player, crystals, level_index, level_name, boss=None):
    pygame.draw.rect(surface, (13, 24, 31), (22, 20, 280, 76), border_radius=12)
    pygame.draw.rect(surface, (63, 83, 78), (22, 20, 280, 76), 2, border_radius=12)
    draw_text(surface, "ARIN", 25, (236, 229, 198), 38, 27)
    for i in range(player.max_health):
        color = (220, 85, 91) if i < player.health else (78, 64, 70)
        pygame.draw.circle(surface, color, (46+i*29, 69), 9)
    draw_text(surface, f"CRYSTALS  {crystals:03d}", 25, (149, 239, 218), 330, 32)
    draw_text(surface, f"GREENORIA  /  {level_index+1}: {level_name}", 24, (239, 230, 190), 700, 32)
    if player.has_sky_jump:
        draw_text(surface, "SKY JUMP  READY", 20, (125, 225, 238), 330, 62)
    if boss and boss.alive:
        pygame.draw.rect(surface, (24, 24, 32), (420, 116, 440, 18), border_radius=6)
        pygame.draw.rect(surface, (170, 72, 76), (423, 119, int(434*boss.health/boss.max_health), 12), border_radius=5)
        draw_text(surface, "THORN KING", 19, (244, 220, 172), 590, 138)


# ===== save_system/save_manager.py =====
WEB = sys.platform == "emscripten"
KEY = "elyndra_save"

class SaveManager:
    def __init__(self, path=None):
        self.path = Path(path or SAVE_FILE)

    def load(self):
        try:
            if WEB:
                import platform
                raw = platform.window.localStorage.getItem(KEY)
                if raw:
                    return json.loads(str(raw))
            elif self.path.exists():
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
        return {"level": 0, "sky_jump": False, "crystals": 0, "completed": []}

    def save(self, data):
        if WEB:
            try:
                import platform
                platform.window.localStorage.setItem(KEY, json.dumps(data))
            except Exception as error:
                print("save failed:", error)
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        temp.replace(self.path)


# ===== core/game.py =====
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(f"{TITLE}  v{VERSION}")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 42)
        self.small_font = pygame.font.Font(None, 27)
        self.save_manager = SaveManager()
        self.save_data = self.save_manager.load()
        self.state = "menu"
        self.level_index = min(int(self.save_data.get("level", 0)), len(LEVELS)-1)
        self.crystals = int(self.save_data.get("crystals", 0))
        self.camera = Camera(WIDTH)
        self.particles = []
        self.projectiles = []
        self.message = ""
        self.message_timer = 0
        self.touch_fingers = {}
        self.touch_direction = 0
        self.difficulty = "NORMAL"
        self._load_level(self.level_index)

    def _load_level(self, index):
        self.level_index = max(0, min(index, len(LEVELS)-1))
        data = LEVELS[self.level_index]
        self.level = data
        self.platforms = [pygame.Rect(*p) for p in data["platforms"]]
        has_power = bool(self.save_data.get("sky_jump", False)) or self.level_index > 0
        self.player = Player(75, 500, has_power)
        self.enemies = [Enemy(kind, x, y) for kind, x, y in data["enemies"]]
        self.boss = ThornKing(data["width"]-270, 520) if data["boss"] else None
        self.crystal_rects = [pygame.Rect(x-9, y-9, 18, 18) for x, y in data["crystals"]]
        self.exit_rect = pygame.Rect(*data["exit"])
        self.hazards = Hazards(data)
        self.player.slip = data['ice']
        self.level_crystals = self.crystals
        self.message, self.message_timer = f"LEVEL {self.level_index+1}: {data['hint']}", 3.0
        self.camera.x = 0
        self.projectiles.clear()
        self.particles.clear()

    async def run(self):
        running = True
        has_touch = False
        while running:
            dt = min(self.clock.tick(FPS)/1000.0, 0.1)
            for event in pygame.event.get():
                if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
                    has_touch = True
                elif not has_touch and event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP) and not getattr(event, "touch", False):
                    # mouse acts as one finger when there is no touch screen
                    kind = pygame.FINGERDOWN if event.type == pygame.MOUSEBUTTONDOWN else pygame.FINGERUP
                    event = pygame.event.Event(kind, finger_id=-1, x=event.pos[0]/WIDTH, y=event.pos[1]/HEIGHT)
                if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
                    finger_id = getattr(event, "finger_id", -1)
                    if event.type == pygame.FINGERUP:
                        self.touch_fingers.pop(finger_id, None)
                    else:
                        control = self._touch_control(event.x * WIDTH, event.y * HEIGHT)
                        if control:
                            self.touch_fingers[finger_id] = control
                        else:
                            self.touch_fingers.pop(finger_id, None)
                    self.touch_direction = (-1 if "left" in self.touch_fingers.values() else 0) + (1 if "right" in self.touch_fingers.values() else 0)
                    if event.type == pygame.FINGERDOWN:
                        controls = list(self.touch_fingers.values())
                        if self.state == "menu":
                            self.state = "playing"
                        elif self.state == "playing":
                            if "jump" in controls and self.player.jump(): self._burst(self.player.rect.midbottom, (120, 232, 220), 7)
                            if "attack" in controls and self.player.attack(): self._attack()
                            if "pause" in controls: self.state = "paused"
                        elif self.state == "paused":
                            self.state = "playing"
                        elif self.state in ("gameover", "victory"):
                            self._restart()
                elif event.type == pygame.QUIT:
                    self._save()
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if self.state == "menu":
                        if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.state = "playing"
                        elif event.key == pygame.K_ESCAPE and sys.platform != 'emscripten':
                            running = False
                    elif self.state == "playing":
                        if event.key == pygame.K_ESCAPE:
                            self.state = "paused"
                        elif event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                            if self.player.jump(): self._burst(self.player.rect.midbottom, (120, 232, 220), 7)
                        elif event.key == pygame.K_j:
                            if self.player.attack(): self._attack()
                    elif self.state == "paused":
                        if event.key == pygame.K_ESCAPE: self.state = "playing"
                        elif event.key == pygame.K_RETURN: self.state = "menu"
                    elif self.state in ("gameover", "victory"):
                        if event.key == pygame.K_RETURN:
                            self._restart()
                        elif event.key == pygame.K_ESCAPE:
                            self.state = "menu"
            steps = max(1, math.ceil(dt*60 - 0.05))
            for _ in range(steps):
                if self.state == "playing":
                    self._update(dt/steps)
            self._draw()
            pygame.display.flip()
            await asyncio.sleep(0)  # let the browser breathe
        pygame.quit()

    def _restart(self):
        if self.state == 'gameover': self.crystals = self.level_crystals
        self._load_level(self.level_index if self.state == 'gameover' else 0)
        self.state = 'playing'

    def _update(self, dt):
        keys = pygame.key.get_pressed()
        self.hazards.move(dt, self.player)
        self.player.update(dt, keys, self.platforms + self.hazards.solids(), self.touch_direction)
        self.hazards.interact(dt, self.player)
        if self.player.on_ground:
            start = self.player.rect.centerx//620*620
            if start <= self.player.rect.x < start+180: self.player.spawn = (start+40, 500)
        for enemy in self.enemies:
            if enemy.alive: enemy.update(dt, self.player, self.platforms, self.projectiles)
        if self.boss and self.boss.alive:
            self.boss.update(dt, self.player, self.platforms, self.projectiles)
            if self.boss.rect.colliderect(self.player.rect): self.player.take_damage(1)
        self.enemies = [e for e in self.enemies if e.alive]
        for projectile in self.projectiles[:]:
            projectile["x"] += projectile["vx"] * dt
            projectile["y"] += projectile["vy"] * dt
            hitbox = pygame.Rect(int(projectile["x"])-6, int(projectile["y"])-6, 13, 13)
            if hitbox.colliderect(self.player.rect):
                self.player.take_damage(1)
                self.projectiles.remove(projectile)
            elif projectile["x"] < self.camera.x-100 or projectile["x"] > self.level["width"]+100:
                self.projectiles.remove(projectile)
        for c in self.crystal_rects[:]:
            if c.colliderect(self.player.rect):
                self.crystal_rects.remove(c)
                self.crystals += 1
                self._burst(c.center, (111, 245, 220), 12)
        self.camera.update(self.player.rect.centerx, self.level["width"], dt)
        for p in self.particles:
            p[0] += p[2]*dt; p[1] += p[3]*dt; p[4] -= dt
        self.particles = [p for p in self.particles if p[4] > 0]
        self.message_timer = max(0, self.message_timer-dt)
        if self.player.dead:
            self.state = "gameover"
        if self.player.rect.colliderect(self.exit_rect) and (not self.boss or not self.boss.alive):
            self._complete_level()

    def _attack(self):
        area = self.player.attack_rect()
        for enemy in self.enemies:
            if area.colliderect(enemy.rect):
                enemy.hit()
                self._burst(enemy.rect.center, (225, 194, 125), 5)
        if self.boss and self.boss.alive and area.colliderect(self.boss.rect):
            self.boss.hit()
            self._burst(self.boss.rect.center, (242, 188, 106), 8)
            if not self.boss.alive:
                self.message = "THE GROVE IS FREE"
                self.message_timer = 3.0

    def _complete_level(self):
        completed = self.save_data.get("completed", [])
        if self.level_index not in completed: completed.append(self.level_index)
        self.save_data["completed"] = completed
        if self.level_index == 0:
            self.save_data["sky_jump"] = True
            self.message = "SKY JUMP UNLOCKED!"
            self.message_timer = 2.5
        if self.level_index >= len(LEVELS)-1:
            self.level_index = 0
            self._save()
            self.level_index = len(LEVELS)-1
            self.state = "victory"
        else:
            self.save_data["level"] = self.level_index+1
            self.save_data["crystals"] = self.crystals
            self._save()
            self._load_level(self.level_index+1)

    def _burst(self, pos, color, count):
        import random
        for _ in range(count):
            angle = random.random()*math.tau
            speed = random.uniform(35, 150)
            self.particles.append([float(pos[0]), float(pos[1]), math.cos(angle)*speed,
                                   math.sin(angle)*speed, random.uniform(.25,.65), color])

    def _save(self):
        self.save_data["level"] = self.level_index
        self.save_data["crystals"] = self.crystals
        self.save_manager.save(self.save_data)

    def _draw_world(self):
        theme = self.level["theme"]
        draw_background(self.screen, theme, self.camera.x)
        ground, grass = THEMES[theme][3], THEMES[theme][4]
        for p in self.platforms:
            r = p.move(-int(self.camera.x), 0)
            pygame.draw.rect(self.screen, ground, r, border_radius=8)
            pygame.draw.rect(self.screen, grass, (r.x, r.y, r.w, 9), border_radius=5)
            for x in range(r.x+14, r.right-12, 38):
                pygame.draw.line(self.screen, grass, (x, r.y+6), (x+5, r.y+17), 3)
        self.hazards.draw(self.screen, self.camera.x)
        for c in self.crystal_rects:
            cx,cy=c.centerx-int(self.camera.x),c.centery
            pygame.draw.polygon(self.screen,(106,242,222),[(cx,cy-12),(cx+9,cy),(cx,cy+12),(cx-9,cy)])
            pygame.draw.polygon(self.screen,(220,255,239),[(cx,cy-8),(cx+3,cy),(cx,cy+6)])
        # exit portal
        ex=self.exit_rect.move(-int(self.camera.x),0)
        pygame.draw.ellipse(self.screen,(35,106,100),ex.inflate(12,10),4)
        pygame.draw.ellipse(self.screen,(120,241,207),ex,3)
        pygame.draw.line(self.screen,(220,255,228),ex.midtop,ex.midbottom,2)
        for enemy in self.enemies: enemy.draw(self.screen,self.camera.x)
        if self.boss and self.boss.alive: self.boss.draw(self.screen,self.camera.x)
        for projectile in self.projectiles:
            pygame.draw.circle(self.screen,(211,116,79),(int(projectile["x"]-self.camera.x),int(projectile["y"])),7)
        self.player.draw(self.screen,self.camera.x)
        for x,y,vx,vy,life,color in self.particles:
            pygame.draw.circle(self.screen,color,(int(x-self.camera.x),int(y)),max(1,int(life*5)))

    def _draw_overlay(self, title, subtitle, footer=""):
        shade=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA); shade.fill((5,12,20,185)); self.screen.blit(shade,(0,0))
        title_img=self.font.render(title,True,(226,244,218))
        self.screen.blit(title_img,title_img.get_rect(center=(WIDTH//2,260)))
        sub=self.small_font.render(subtitle,True,(158,208,190))
        self.screen.blit(sub,sub.get_rect(center=(WIDTH//2,325)))
        if footer:
            f=self.small_font.render(footer,True,(219,199,151))
            self.screen.blit(f,f.get_rect(center=(WIDTH//2,390)))

    def _touch_control(self, x, y):
        """Map screen touches to large, phone-friendly virtual buttons."""
        if self._pause_tapped(x, y):
            return 'pause'
        if y < HEIGHT * 0.68:
            return None
        if x < 150: return "left"
        if x < 300: return "right"
        if x > 1070: return "attack"
        if x > 850: return "jump"
        return None

    def _pause_tapped(self, x, y):
        return x > 1190 and y < 90

    def _draw_touch_controls(self):
        # Subtle touch zones: left/right, jump and attack.
        if getattr(self, '_controls', None):
            for area in ((20, 550, 270, 165), (850, 550, 370, 165), (1205, 22, 50, 52)):
                self.screen.blit(self._controls, area[:2], area)
            return
        overlay = self._controls = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        controls = [(85, 630, 62, "◀"), (225, 630, 62, "▶"),
                    (930, 630, 76, "JUMP"), (1140, 630, 76, "HIT")]
        for cx, cy, radius, label in controls:
            pygame.draw.circle(overlay, (220, 245, 235, 72), (cx, cy), radius)
            pygame.draw.circle(overlay, (220, 245, 235, 145), (cx, cy), radius, 4)
            image = self.small_font.render(label, True, (245, 255, 248))
            overlay.blit(image, image.get_rect(center=(cx, cy)))
        pygame.draw.rect(overlay, (220, 245, 235, 110), (1212, 28, 12, 40))
        pygame.draw.rect(overlay, (220, 245, 235, 110), (1234, 28, 12, 40))
        self.screen.blit(overlay, (0, 0))

    def _draw(self):
        self._draw_world()
        if self.state in ("playing","paused","gameover","victory"):
            draw_hud(self.screen,self.player,self.crystals,self.level_index,self.level["name"],self.boss)
        if self.state=="menu":
            self._draw_overlay("ELYNDRA","BEYOND THE FORGOTTEN WORLDS","Tap or press ENTER to begin")
            draw_text(self.screen,"GREENORIA PROTOTYPE  /  v"+VERSION,22,(132,181,163),490,455)
        elif self.state=="paused":
            self._draw_overlay("PAUSED","Tap or press ESC to resume","ENTER: title screen")
        elif self.state=="gameover":
            self._draw_overlay("THE LIGHT FADES","Arin has fallen","Tap or press ENTER to retry")
        elif self.state=="victory":
            self._draw_overlay("GREENORIA RESTORED","The first heart of Elyndra shines again","Prototype complete — more worlds can be added")
        if self.state == "playing":
            self._draw_touch_controls()
        if self.message_timer>0 and self.state=="playing":
            img=self.font.render(self.message,True,(231,246,205))
            self.screen.blit(img,img.get_rect(center=(WIDTH//2,190)))


# ===== start =====
async def main():
    await Game().run()

asyncio.run(main())
