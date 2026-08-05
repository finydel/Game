import pygame
import sys
import random
import math
import time
import json
import os

pygame.init()
pygame.mixer.init()

V_W = 1200
V_H = 560

w = 1200
h = 560
current_flags = pygame.RESIZABLE
screen = pygame.display.set_mode((w, h), current_flags)
pygame.display.set_caption("HEART ATTACK — Release 1.1")
clock = pygame.time.Clock()

COLOR_BG = (8, 6, 12)
COLOR_HEART = (255, 15, 65)
COLOR_LINE = (0, 240, 255)
COLOR_TEXT = (245, 242, 250)

font_title = pygame.font.SysFont("Impact", 85)
font_subtitle = pygame.font.SysFont("Arial", 22, bold=True)
font_level = pygame.font.SysFont("Impact", 46)
font_btn = pygame.font.SysFont("Arial", 24, bold=True)
font_alarm = pygame.font.SysFont("Impact", 38)
font_percent = pygame.font.SysFont("Arial", 22, bold=True)

radius = 60.0
l_x = 0.0
r_x = 1200.0
c = 600
game_state = "main_menu"
speed_factor = 7

levels = [
    {"name": "ATTACK 01: NEKOZILLA", "speed": 4.5, "color": (46, 204, 113), "diff": "EASY", "duration": 30.0, "best": 0, "track": "music1.mp3"},
    {"name": "ATTACK 02: DINO", "speed": 7.5, "color": (241, 196, 15), "diff": "MEDIUM", "duration": 45.0, "best": 0, "track": "music2.mp3"},
    {"name": "ATTACK 03: CLOSE", "speed": 13.0, "color": (231, 76, 60), "diff": "HARD", "duration": 60.0, "best": 0, "track": "music3.mp3"}
]
current_level_idx = 0
center_size = random.choice(["l", "r"])

volume_level = 0.5
is_fullscreen = False

storm_active, screen_tilt, tilt_velocity, storm_timer, successful_hits, level_time_passed = False, 0.0, 0.0, 0.0, 0, 0.0
death_percent = 0
heart_color_r, heart_color_g, heart_color_b = 255, 15, 65
death_timer = 0.0

hover_play = hover_exit = hover_start = hover_settings = 0.0

stars = [(random.randint(0, V_W), random.randint(0, V_H), random.uniform(0.3, 1.0), random.uniform(0.5, 2.0)) for _ in range(120)]

def draw_gradient(surf, rect, color1, color2, vertical=True):
    r1, g1, b1 = color1
    r2, g2, b2 = color2
    for y in range(rect.height):
        ratio = y / rect.height if vertical else 0.5
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        pygame.draw.line(surf, (r, g, b), (rect.x, rect.y + y), (rect.x + rect.width, rect.y + y))

def draw_level_background(surf, level_idx, dt, elapsed):
    if level_idx == 0:
        draw_gradient(surf, pygame.Rect(0, 0, V_W, V_H), (6, 4, 10), (16, 10, 24))
    elif level_idx == 1:
        surf.fill((8, 6, 12))
        wave_offset = math.sin(elapsed * 0.8) * 40
        for i in range(0, V_H, 20):
            y = i + wave_offset * 0.5
            alpha = int(40 + 20 * math.sin(elapsed * 1.2 + i * 0.05))
            pygame.draw.line(surf, (60, 50, 30, alpha), (0, y % V_H), (V_W, (y + 30) % V_H), 2)
        for i in range(0, V_H, 30):
            y2 = i - wave_offset * 0.7
            alpha2 = int(30 + 15 * math.sin(elapsed * 0.9 + i * 0.03))
            pygame.draw.line(surf, (80, 70, 40, alpha2), (0, y2 % V_H), (V_W, (y2 + 20) % V_H), 1)
    elif level_idx == 2:
        pulse = 0.5 + 0.5 * math.sin(elapsed * 3.0)
        r = int(20 + 20 * pulse)
        g = int(6 + 6 * pulse)
        b = int(12 + 8 * pulse)
        surf.fill((r, g, b))
        for x in range(0, V_W, 50):
            alpha_edge = int(60 + 40 * math.sin(elapsed * 2.0 + x * 0.02))
            pygame.draw.line(surf, (200, 20, 30, alpha_edge), (x, 0), (x + 20, V_H), 1)
        for y in range(0, V_H, 40):
            alpha_edge2 = int(60 + 40 * math.sin(elapsed * 1.7 + y * 0.03))
            pygame.draw.line(surf, (200, 20, 30, alpha_edge2), (0, y), (V_W, y + 30), 1)
        if pulse > 0.8:
            flash = pygame.Surface((V_W, V_H), pygame.SRCALPHA)
            flash.fill((255, 0, 0, int(30 * (pulse - 0.8) * 5)))
            surf.blit(flash, (0, 0))

def create_smooth_heart_texture(radius, color):
    surf_size = int(radius * 4)
    if surf_size < 10: surf_size = 10
    surf = pygame.Surface((surf_size, surf_size), pygame.SRCALPHA)
    center = surf_size // 2
    r_h = color[0]
    g_h = color[1]
    b_h = color[2]
    for r in range(int(radius) + 35, int(radius), -1):
        alpha = int((1.0 - (r - int(radius)) / 35) ** 2 * 45)
        pygame.draw.circle(surf, (r_h, g_h, b_h, alpha), (center, center), r)
    pygame.draw.circle(surf, color, (center, center), int(radius))
    if radius > 15:
        pygame.draw.circle(surf, (255, 255, 255, 190), (center, center), int(radius) - 14, 4)
    return surf

def create_smooth_line_texture(length, thickness, color):
    surf = pygame.Surface((thickness * 4, length), pygame.SRCALPHA)
    center_x = thickness * 2
    r_c = color[0]
    g_c = color[1]
    b_c = color[2]
    for t in range(thickness * 2, thickness // 2, -1):
        alpha = int((1.0 - (t - thickness//2) / (thickness * 1.5)) * 40)
        pygame.draw.line(surf, (r_c, g_c, b_c, alpha), (center_x - t, 0), (center_x - t, length), 1)
        pygame.draw.line(surf, (r_c, g_c, b_c, alpha), (center_x + t, 0), (center_x + t, length), 1)
    pygame.draw.line(surf, color, (center_x, 0), (center_x, length), thickness)
    return surf

hd_line_texture = create_smooth_line_texture(560, 6, COLOR_LINE)

audio_available = True
try:
    sound_perfect = pygame.mixer.Sound("perfect.wav")
    sound_alarm = pygame.mixer.Sound("alarm.wav")
except Exception:
    audio_available = False

def update_audio_volumes():
    if audio_available:
        pygame.mixer.music.set_volume(volume_level * 0.7)
        sound_perfect.set_volume(volume_level)
        sound_alarm.set_volume(volume_level * 0.8)

def save_game_data():
    bests = [lvl["best"] for lvl in levels]
    try:
        with open("save_data.json", "w") as f:
            json.dump({"bests": bests, "volume": volume_level, "fullscreen": is_fullscreen}, f)
    except Exception:
        pass

def load_game_data():
    global volume_level, is_fullscreen, current_flags, screen
    if os.path.exists("save_data.json"):
        try:
            with open("save_data.json", "r") as f:
                data = json.load(f)
            if isinstance(data, dict):
                bests = data.get("bests",)
                volume_level = data.get("volume", 0.5)
                is_fullscreen = data.get("fullscreen", False)
                for i, b in enumerate(bests):
                    if i < len(levels): levels[i]["best"] = b
                current_flags = pygame.FULLSCREEN if is_fullscreen else pygame.RESIZABLE
                screen = pygame.display.set_mode((w, h), current_flags)
                update_audio_volumes()
        except Exception:
            pass

load_game_data()

def lerp(start, end, alpha):
    return start + (end - start) * alpha

class ParticleSystem:
    def __init__(self):
        self.particles = []
    def spawn(self, x, y, color): pass
    def update(self): pass
    def draw(self, surface, offset_x=0): pass

particles = ParticleSystem()

def draw_glow_button(surf, rect, text, hover, base_color, glow_color, text_color=COLOR_TEXT, border_radius=10, shadow_offset=6):
    shadow_rect = rect.move(shadow_offset, shadow_offset)
    pygame.draw.rect(surf, (0, 0, 0, 80), shadow_rect, border_radius=border_radius)
    if hover > 0.5:
        glow_surf = pygame.Surface((rect.width + 20, rect.height + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (*glow_color, int(40 * hover)), (10, 10, rect.width, rect.height), border_radius=border_radius)
        surf.blit(glow_surf, (rect.x - 10, rect.y - 10))
    color = (int(base_color[0] + (glow_color[0] - base_color[0]) * hover),
             int(base_color[1] + (glow_color[1] - base_color[1]) * hover),
             int(base_color[2] + (glow_color[2] - base_color[2]) * hover))
    pygame.draw.rect(surf, color, rect, border_radius=border_radius)
    text_surf = font_btn.render(text, True, text_color)
    surf.blit(text_surf, (rect.centerx - text_surf.get_width() // 2, rect.centery - text_surf.get_height() // 2))

running = True
while running:
    dt = clock.tick(60) / 1000.0

    window_w, window_h = screen.get_size()
    real_m_x, real_m_y = pygame.mouse.get_pos()

    view_aspect = V_W / V_H
    window_aspect = window_w / window_h
    if window_aspect > view_aspect:
        scale = window_h / V_H
        offset_x = (window_w - V_W * scale) // 2
        offset_y = 0
    else:
        scale = window_w / V_W
        offset_x = 0
        offset_y = (window_h - V_H * scale) // 2

    virt_x = (real_m_x - offset_x) / scale
    virt_y = (real_m_y - offset_y) / scale
    m_x = int(virt_x)
    m_y = int(virt_y)

    if game_state == "game" and radius < 60.0:
        radius += 85.0 * dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.VIDEORESIZE and not is_fullscreen:
            w, h = event.w, event.h
            screen = pygame.display.set_mode((w, h), pygame.RESIZABLE)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if game_state == "game":
                game_state = "level_select"
                pygame.mixer.music.stop()
                try: sound_alarm.stop()
                except: pass
            elif game_state in ["level_select", "settings"]:
                game_state = "main_menu"
            elif game_state == "death_screen":
                game_state = "level_select"
            else:
                running = False

        if game_state == "main_menu" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if 500 <= m_x <= 700 and 220 <= m_y <= 270:
                game_state = "level_select"
            if 500 <= m_x <= 700 and 290 <= m_y <= 340:
                game_state = "settings"
            if 500 <= m_x <= 700 and 360 <= m_y <= 405:
                running = False

        elif game_state == "settings" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if 450 <= m_x <= 510 and 240 <= m_y <= 290:
                volume_level = max(0.0, volume_level - 0.1)
                update_audio_volumes()
                save_game_data()
            if 690 <= m_x <= 750 and 240 <= m_y <= 290:
                volume_level = min(1.0, volume_level + 0.1)
                update_audio_volumes()
                save_game_data()
            if 450 <= m_x <= 750 and 330 <= m_y <= 380:
                is_fullscreen = not is_fullscreen
                current_flags = pygame.FULLSCREEN if is_fullscreen else pygame.RESIZABLE
                screen = pygame.display.set_mode((w, h), current_flags)
                save_game_data()
            if 500 <= m_x <= 700 and 430 <= m_y <= 480:
                game_state = "main_menu"

        elif game_state == "level_select" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if 250 <= m_x <= 310 and 240 <= m_y <= 320:
                current_level_idx = (current_level_idx - 1) % len(levels)
            if 890 <= m_x <= 950 and 240 <= m_y <= 320:
                current_level_idx = (current_level_idx + 1) % len(levels)
            if 450 <= m_x <= 750 and 380 <= m_y <= 440:
                lvl = levels[current_level_idx]
                speed_factor = lvl["speed"]
                l_x, r_x, radius = 0, 1200, 60.0
                center_size = random.choice(["l", "r"])
                storm_active, screen_tilt, tilt_velocity, storm_timer, successful_hits, level_time_passed = False, 0.0, 0.0, 0.0, 0, 0.0
                heart_color_r, heart_color_g, heart_color_b = 255, 15, 65
                game_state = "game"
                try:
                    pygame.mixer.music.load(lvl["track"])
                    update_audio_volumes()
                    pygame.mixer.music.play(-1)
                except: pass

        elif game_state == "death_screen" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if 500 <= m_x <= 700 and 380 <= m_y <= 430:
                game_state = "level_select"

        elif game_state == "game" and event.type == pygame.MOUSEBUTTONDOWN:
            offset_x = int(screen_tilt)
            if event.button == 1:
                radius = 38.0
                if center_size == "l" and 510 <= l_x <= 600:
                    l_x, successful_hits, center_size = 0, successful_hits + 1, random.choice(["l", "r"])
                else:
                    death_percent = int((level_time_passed / levels[current_level_idx]["duration"]) * 100)
                    if death_percent > levels[current_level_idx]["best"]: levels[current_level_idx]["best"] = death_percent
                    save_game_data()
                    death_timer, game_state = 0.0, "death_anim"
                    pygame.mixer.music.stop()
                    try: sound_alarm.stop()
                    except: pass
            if event.button == 3:
                radius = 38.0
                if center_size == "r" and 600 <= r_x <= 690:
                    r_x, successful_hits, center_size = 1200, successful_hits + 1, random.choice(["l", "r"])
                else:
                    death_percent = int((level_time_passed / levels[current_level_idx]["duration"]) * 100)
                    if death_percent > levels[current_level_idx]["best"]: levels[current_level_idx]["best"] = death_percent
                    save_game_data()
                    death_timer, game_state = 0.0, "death_anim"
                    pygame.mixer.music.stop()
                    try: sound_alarm.stop()
                    except: pass

    if game_state == "game":
        current_max_duration = levels[current_level_idx]["duration"]
        level_time_passed = min(current_max_duration, level_time_passed + dt)
        if level_time_passed >= current_max_duration:
            levels[current_level_idx]["best"] = 100
            save_game_data()
            game_state = "level_select"
            pygame.mixer.music.stop()

        if successful_hits >= 6 and not storm_active:
            storm_active = True
            tilt_velocity = random.choice([-240.0, 240.0])
            try: sound_alarm.play(-1)
            except: pass

        if storm_active:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_a]: tilt_velocity -= 750.0 * dt
            if keys[pygame.K_d]: tilt_velocity += 750.0 * dt
            tilt_velocity += random.choice([-150.0, 150.0]) * dt
            screen_tilt += tilt_velocity * dt

            if abs(screen_tilt) > 220:
                death_percent = int((level_time_passed / levels[current_level_idx]["duration"]) * 100)
                if death_percent > levels[current_level_idx]["best"]:
                    levels[current_level_idx]["best"] = death_percent
                    save_game_data()
                death_timer, game_state = 0.0, "death_anim"
                pygame.mixer.music.stop()
                try: sound_alarm.stop()
                except: pass

            if abs(screen_tilt) < 15.0 and abs(tilt_velocity) < 80.0:
                storm_active, screen_tilt, tilt_velocity, storm_timer, successful_hits = False, 0.0, 0.0, 0.0, 0
                try: sound_alarm.stop()
                except: pass
            else: storm_timer = 0.0
        else:
            screen_tilt += (0.0 - screen_tilt) * 8.0 * dt

        if center_size == "l":
            l_x += speed_factor
            if l_x >= 600:
                death_percent = int((level_time_passed / levels[current_level_idx]["duration"]) * 100)
                if death_percent > levels[current_level_idx]["best"]:
                    levels[current_level_idx]["best"] = death_percent
                    save_game_data()
                death_timer, game_state = 0.0, "death_anim"
                pygame.mixer.music.stop()
                try: sound_alarm.stop()
                except: pass
        elif center_size == "r":
            r_x -= speed_factor
            if r_x <= 600:
                death_percent = int((level_time_passed / levels[current_level_idx]["duration"]) * 100)
                if death_percent > levels[current_level_idx]["best"]:
                    levels[current_level_idx]["best"] = death_percent
                    save_game_data()
                death_timer, game_state = 0.0, "death_anim"
                pygame.mixer.music.stop()
                try: sound_alarm.stop()
                except: pass

    elif game_state == "death_anim":
        death_timer += dt
        radius = max(1.0, radius - 45.0 * dt)
        heart_color_r = max(60, heart_color_r - 280 * dt)
        heart_color_g = min(60, heart_color_g + 80 * dt)
        heart_color_b = min(60, heart_color_b + 40 * dt)
        if death_timer >= 1.4: game_state = "death_screen"

    view = pygame.Surface((V_W, V_H))

    if game_state in ["main_menu", "settings", "level_select", "death_screen"]:
        draw_gradient(view, pygame.Rect(0, 0, V_W, V_H), (12, 8, 20), (30, 20, 45))
        for star in stars:
            x, y, brightness, speed = star
            brightness = 0.5 + 0.5 * math.sin(time.time() * speed + x)
            alpha = int(255 * brightness * 0.7)
            pygame.draw.circle(view, (255, 255, 255, alpha), (int(x), int(y)), 1 if brightness > 0.7 else 0)
    elif game_state == "game":
        draw_level_background(view, current_level_idx, dt, time.time())

    if game_state == "main_menu":
        title_surf = font_title.render("HEART ATTACK", True, COLOR_HEART)
        pulse = 1.0 + 0.02 * math.sin(time.time() * 3)
        title_rect = title_surf.get_rect(center=(c, 70))
        view.blit(title_surf, (title_rect.x, title_rect.y))
        shadow = font_title.render("HEART ATTACK", True, (0, 0, 0, 80))
        view.blit(shadow, (title_rect.x + 4, title_rect.y + 4))
        sub_surf = font_subtitle.render("CARDIOVASCULAR RHYTHM THRILLER", True, (180, 160, 200))
        view.blit(sub_surf, (c - sub_surf.get_width() // 2, 160))

        hover_play = lerp(hover_play, 1.0 if (500 <= m_x <= 700 and 220 <= m_y <= 270) else 0.0, 0.15)
        hover_settings = lerp(hover_settings, 1.0 if (500 <= m_x <= 700 and 290 <= m_y <= 340) else 0.0, 0.15)
        hover_exit = lerp(hover_exit, 1.0 if (500 <= m_x <= 700 and 360 <= m_y <= 405) else 0.0, 0.15)

        btn_w, btn_h = 200, 50
        draw_glow_button(view, pygame.Rect(500, 220, btn_w, btn_h), "ENTER CORE", hover_play, (40, 40, 50), (0, 200, 100), border_radius=12, shadow_offset=6)
        draw_glow_button(view, pygame.Rect(500, 290, btn_w, btn_h), "SETTINGS", hover_settings, (40, 40, 50), (100, 140, 255), border_radius=12, shadow_offset=6)
        draw_glow_button(view, pygame.Rect(500, 360, btn_w, btn_h), "TERMINATE", hover_exit, (40, 40, 50), (200, 50, 80), border_radius=12, shadow_offset=6)

    elif game_state == "settings":
        view.blit(font_level.render("CORE CONFIGURATION", True, COLOR_HEART), (600 - font_level.render("CORE CONFIGURATION", True, COLOR_HEART).get_width() // 2, 80))
        vol_percent = int(volume_level * 100)
        view.blit(font_btn.render(f"AUDIO VOLUME: {vol_percent}%", True, COLOR_LINE), (600 - font_btn.render(f"AUDIO VOLUME: {vol_percent}%", True, COLOR_LINE).get_width() // 2, 190))

        pygame.draw.rect(view, (50, 50, 70), (450, 240, 60, 50), border_radius=10)
        pygame.draw.rect(view, (50, 50, 70), (690, 240, 60, 50), border_radius=10)
        view.blit(font_btn.render("-", True, COLOR_TEXT), (473, 250))
        view.blit(font_btn.render("+", True, COLOR_TEXT), (713, 250))

        pygame.draw.rect(view, (20, 18, 30), (530, 260, 140, 12), border_radius=6)
        pygame.draw.rect(view, COLOR_LINE, (530, 260, int(140 * volume_level), 12), border_radius=6)

        screen_mode_label = "DISPLAY: FULLSCREEN" if is_fullscreen else "DISPLAY: WINDOW (RESIZABLE)"
        mode_rect = pygame.Rect(450, 330, 300, 50)
        pygame.draw.rect(view, (40, 35, 60), mode_rect, border_radius=12)
        mode_surf = font_btn.render(screen_mode_label, True, COLOR_TEXT)
        view.blit(mode_surf, (600 - mode_surf.get_width() // 2, 342))

        return_rect = pygame.Rect(500, 430, 200, 50)
        if 500 <= m_x <= 700 and 430 <= m_y <= 480:
            pygame.draw.rect(view, (200, 50, 70), return_rect, border_radius=12)
        else:
            pygame.draw.rect(view, (100, 30, 50), return_rect, border_radius=12)
        view.blit(font_btn.render("RETURN", True, COLOR_TEXT), (600 - font_btn.render("RETURN", True, COLOR_TEXT).get_width() // 2, 442))

    elif game_state == "level_select":
        lvl = levels[current_level_idx]
        view.blit(font_level.render(lvl["name"], True, COLOR_TEXT), (600 - font_level.render(lvl["name"], True, COLOR_TEXT).get_width() // 2, 100))
        view.blit(font_btn.render(f"RISK INDEX: {lvl['diff']}", True, lvl["color"]), (600 - font_btn.render(f"RISK INDEX: {lvl['diff']}", True, lvl["color"]).get_width() // 2, 165))
        view.blit(font_percent.render(f"SURVIVED: {lvl['best']}%", True, (150, 145, 160)), (600 - font_percent.render(f"SURVIVED: {lvl['best']}%", True, (150, 145, 160)).get_width() // 2, 210))

        pygame.draw.rect(view, (30, 25, 40), (450, 250, 300, 12), border_radius=6)
        pygame.draw.rect(view, COLOR_LINE, (450, 250, int(300 * (lvl['best']/100.0)), 12), border_radius=6)

        arr_l = (0, 230, 255) if (250 <= m_x <= 310 and 240 <= m_y <= 320) else (70, 65, 85)
        pygame.draw.polygon(view, arr_l, [(310, 240), (310, 320), (250, 280)])
        arr_r = (0, 230, 255) if (890 <= m_x <= 950 and 240 <= m_y <= 320) else (70, 65, 85)
        pygame.draw.polygon(view, arr_r, [(890, 240), (890, 320), (950, 280)])

        hover_start = lerp(hover_start, 1.0 if (450 <= m_x <= 750 and 380 <= m_y <= 440) else 0.0, 0.15)
        start_rect = pygame.Rect(450, 380, 300, 60)
        if hover_start > 0.5:
            glow = pygame.Surface((start_rect.width + 20, start_rect.height + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow, (46, 204, 113, int(40 * hover_start)), (10, 10, start_rect.width, start_rect.height), border_radius=14)
            view.blit(glow, (start_rect.x - 10, start_rect.y - 10))
        color = (int(35 + 11 * hover_start), int(35 + 169 * hover_start), int(45 + 68 * hover_start))
        pygame.draw.rect(view, (3, 2, 6), (454, 384, 300, 60), border_radius=14)
        pygame.draw.rect(view, color, start_rect, border_radius=14)
        view.blit(font_level.render("PULSE START", True, COLOR_TEXT), (600 - font_level.render("PULSE START", True, COLOR_TEXT).get_width() // 2, 388))

    elif game_state in ["game", "death_anim"]:
        offset_x = int(screen_tilt)
        if storm_active and game_state == "game": offset_x += random.randint(-4, 4)

        if game_state == "game" and current_level_idx == 2:
            current_line_pos = l_x if center_size == "l" else r_x
            dist_to_center = abs(current_line_pos - 600)
            if dist_to_center < 150:
                shake_fx = int((150 - dist_to_center) / 10)
                offset_x += random.randint(-shake_fx, shake_fx)

        render_c = 600 + offset_x

        if game_state == "game":
            if center_size == "l":
                pygame.draw.line(view, (0, 70, 85), (int(l_x) + offset_x - 3, 0), (int(l_x) + offset_x - 3, 560), 12)
                view.blit(hd_line_texture, (int(l_x + offset_x) - hd_line_texture.get_width()//2, 0))
            elif center_size == "r":
                pygame.draw.line(view, (0, 70, 85), (int(r_x) + offset_x - 3, 0), (int(r_x) + offset_x - 3, 560), 12)
                view.blit(hd_line_texture, (int(r_x + offset_x) - hd_line_texture.get_width()//2, 0))

        if game_state == "game":
            glow_surf = pygame.Surface((int(radius) * 3, int(radius) * 3), pygame.SRCALPHA)
            r_h = COLOR_HEART[0]
            g_h = COLOR_HEART[1]
            b_h = COLOR_HEART[2]
            for r in range(int(radius) + 35, int(radius), -1):
                alpha = int((1.0 - (r - int(radius)) / 35) ** 2 * 40)
                pygame.draw.circle(glow_surf, (r_h, g_h, b_h, alpha), (int(radius)*1.5, int(radius)*1.5), r)
            view.blit(glow_surf, (render_c - int(radius)*1.5, 280 - int(radius)*1.5))

        pygame.draw.circle(view, (int(heart_color_r), int(heart_color_g), int(heart_color_b)), (render_c, 280), int(radius))
        if radius > 15:
            pygame.draw.circle(view, COLOR_TEXT, (render_c, 280), int(radius) - 14, 4)

        if game_state == "game" and storm_active:
            alarm_text = "⚠️ ATTACK CRITICAL! SYNCHRONIZE WITH A / D ⚠️"
            alarm_surf = font_alarm.render(alarm_text, True, COLOR_LINE)
            shadow_alarm = font_alarm.render(alarm_text, True, (0,0,0,80))
            view.blit(shadow_alarm, (600 - alarm_surf.get_width() // 2 + 3, 478))
            view.blit(alarm_surf, (600 - alarm_surf.get_width() // 2, 475))
            danger_w = int(abs(screen_tilt) * 1.6)
            danger_surf = pygame.Surface((danger_w, 560), pygame.SRCALPHA)
            danger_surf.fill((200, 15, 40, int(min(160, danger_w * 0.9))))
            view.blit(danger_surf, (1200 - danger_w, 0) if screen_tilt > 0 else (0, 0))

        if game_state == "game" and current_level_idx == 2 and storm_active:
            pygame.draw.rect(view, (231, 76, 60), (0, 0, 1200, 560), 4)

        current_max_duration = levels[current_level_idx]["duration"]
        progress_ratio = level_time_passed / current_max_duration
        pygame.draw.rect(view, (28, 22, 38), (300, 16, 600, 8), border_radius=4)
        pygame.draw.rect(view, COLOR_LINE, (300, 16, int(600 * progress_ratio), 8), border_radius=4)
        perc_text = f"{int(progress_ratio * 100)}%"
        perc_surf = font_percent.render(perc_text, True, COLOR_TEXT)
        shadow_perc = font_percent.render(perc_text, True, (0,0,0,60))
        view.blit(shadow_perc, (917, 8))
        view.blit(perc_surf, (915, 7))

    elif game_state == "death_screen":
        view.blit(font_title.render("HEART FAILURE", True, (240, 30, 60)), (600 - font_title.render("HEART FAILURE", True, (240, 30, 60)).get_width() // 2, 130))
        death_text = f"PULSE FLATLINED AT: {death_percent}%"
        death_surf = font_level.render(death_text, True, COLOR_TEXT)
        shadow_death = font_level.render(death_text, True, (0,0,0,80))
        view.blit(shadow_death, (600 - death_surf.get_width() // 2 + 3, 238))
        view.blit(death_surf, (600 - death_surf.get_width() // 2, 235))

        return_rect = pygame.Rect(500, 380, 200, 50)
        if 500 <= m_x <= 700 and 380 <= m_y <= 430:
            pygame.draw.rect(view, (46, 204, 113), return_rect, border_radius=12)
        else:
            pygame.draw.rect(view, (40, 40, 50), return_rect, border_radius=12)
        view.blit(font_btn.render("RETURN", True, COLOR_TEXT), (600 - font_btn.render("RETURN", True, COLOR_TEXT).get_width() // 2, 392))

    screen.fill((0, 0, 0))
    scaled_w = int(V_W * scale)
    scaled_h = int(V_H * scale)
    scaled_view = pygame.transform.smoothscale(view, (scaled_w, scaled_h))
    screen.blit(scaled_view, (offset_x, offset_y))

    pygame.display.flip()

pygame.quit()
sys.exit()