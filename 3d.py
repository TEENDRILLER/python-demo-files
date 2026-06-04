import pygame
import ctypes
import sys
import math

# 1. Initialize Window & System Metrics
pygame.init()
user32 = ctypes.windll.user32
# Dynamic calculation of full monitors dimensions
SCREEN_WIDTH = user32.GetSystemMetrics(0)
SCREEN_HEIGHT = user32.GetSystemMetrics(1)

# Create a borderless window matching your exact screen resolution
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.NOFRAME)

# 2. Inject Win32 Hook for Desktop Wallpaper Transparency & Pass-Through Click support
hwnd = pygame.display.get_wm_info()["window"]
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020  # Allows mouse clicks to click on things BEHIND the wallpaper
LWA_COLORKEY = 0x00000001

style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
# Combine layered and transparent properties so you can still click desktop icons
user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_TRANSPARENT)
# Assign Pure Black RGB(0,0,0) as the invisible key color
user32.SetLayeredWindowAttributes(hwnd, 0x00000000, 0, LWA_COLORKEY)

# 3. Snake Physics Settings
SNAKE_LENGTH = 30       # Number of body segments
SEGMENT_RADIUS = 15     # Thickness of the snake body
SPEED = 7.0             # Pixels the head advances per frame towards cursor

# Track coordinates of all segments (Start off-screen)
snake_segments = [[-100, -100] for _ in range(SNAKE_LENGTH)]

# 4. Color Palette (Bright tracking colors)
COLOR_KEY = (0, 0, 0)         # Transformed into transparent by OS layer
HEAD_COLOR = (46, 204, 113)    # Bright Emerald Green
BODY_COLOR = (39, 174, 96)     # Deep Forest Green
TONGUE_COLOR = (231, 76, 60)   # Crimson Red

# Runtime tracking variable to animate snake breathing/tongue flicking
tick_counter = 0
clock = pygame.time.Clock()

# Main Application Loop
while True:
    # Process Windows OS Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            pygame.quit()
            sys.exit()

    # Clear screen to pure black (which strips out into absolute transparency)
    screen.fill(COLOR_KEY)
    
    # 5. Capture Real-Time Mouse Position
    mouse_x, mouse_y = pygame.mouse.get_pos()
    
    # 6. Physics Calculations (Head Trajectory)
    head_x, head_y = snake_segments[0]
    dx = mouse_x - head_x
    dy = mouse_y - head_y
    distance = math.hypot(dx, dy)
    
    # Move head forward if it hasn't reached the cursor yet
    if distance > 5:
        angle = math.atan2(dy, dx)
        snake_segments[0][0] += math.cos(angle) * SPEED
        snake_segments[0][1] += math.sin(angle) * SPEED
    
    # 7. Physics Calculations (Body Segment Lag Chains)
    for i in range(1, SNAKE_LENGTH):
        prev_x, prev_y = snake_segments[i-1]
        curr_x, curr_y = snake_segments[i]
        
        # Keep distance exactly uniform between segments to resemble a backbone
        dist_to_prev = math.hypot(prev_x - curr_x, prev_y - curr_y)
        min_distance = SEGMENT_RADIUS * 0.8 # Overlap segments slightly for a smooth skin feel
        
        if dist_to_prev > min_distance:
            segment_angle = math.atan2(prev_y - curr_y, prev_x - curr_x)
            snake_segments[i][0] = prev_x - math.cos(segment_angle) * min_distance
            snake_segments[i][1] = prev_y - math.sin(segment_angle) * min_distance

    # 8. Render Snake to the Screen (Draw back-to-front so head overlaps body)
    for i in reversed(range(1, SNAKE_LENGTH)):
        # Calculate dynamic size scaling (taper down towards the tail)
        taper_factor = (SNAKE_LENGTH - i) / SNAKE_LENGTH
        current_radius = int(SEGMENT_RADIUS * (0.4 + 0.6 * taper_factor))
        
        # Color shifting down the body segments
        color_fade = int(50 * (i / SNAKE_LENGTH))
        segment_color = (
            max(0, BODY_COLOR[0] - color_fade),
            max(100, BODY_COLOR[1] - color_fade),
            max(0, BODY_COLOR[2] - color_fade)
        )
        pygame.draw.circle(screen, segment_color, (int(snake_segments[i][0]), int(snake_segments[i][1])), current_radius)

    # 9. Render Head and Details
    head_pos = (int(snake_segments[0][0]), int(snake_segments[0][1]))
    pygame.draw.circle(screen, HEAD_COLOR, head_pos, SEGMENT_RADIUS)

    # Draw Eyes looking toward the cursor orientation
    if distance > 0:
        look_angle = math.atan2(dy, dx)
        
        # Offset coordinates for left and right eyes
        eye_dist = 7
        eye_angle_offset = 0.5
        
        left_eye_x = head_pos[0] + math.cos(look_angle - eye_angle_offset) * eye_dist
        left_eye_y = head_pos[1] + math.sin(look_angle - eye_angle_offset) * eye_dist
        right_eye_x = head_pos[0] + math.cos(look_angle + eye_angle_offset) * eye_dist
        right_eye_y = head_pos[1] + math.sin(look_angle + eye_angle_offset) * eye_dist
        
        pygame.draw.circle(screen, (255, 255, 255), (int(left_eye_x), int(left_eye_y)), 3)
        pygame.draw.circle(screen, (255, 255, 255), (int(right_eye_x), int(right_eye_y)), 3)
        
        # Flickering tongue calculation 
        tick_counter += 1
        if tick_counter % 20 < 10: # Only draw tongue every half second cycle
            tongue_len = 12
            tongue_tip_x = head_pos[0] + math.cos(look_angle) * tongue_len
            tongue_tip_y = head_pos[1] + math.sin(look_angle) * tongue_len
            pygame.draw.line(screen, TONGUE_COLOR, head_pos, (int(tongue_tip_x), int(tongue_tip_y)), 3)

    # Refresh displays 
    pygame.display.flip()
    clock.tick(60) # Lock performance safely at 60 Frames Per Second
