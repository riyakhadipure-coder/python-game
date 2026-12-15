import pygame
import random
import math
import array

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

info = pygame.display.Info()
W, H = info.current_w, info.current_h
screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
clock = pygame.time.Clock()

def make_sound(freq, duration=0.07, vol=0.25):
    sr = 22050
    n = int(sr * duration)
    buf = array.array("h", [int(vol * 32767 * math.sin(2 * math.pi * freq * (i / sr)) * (1 - i / n)) for i in range(n)])
    return pygame.mixer.Sound(buffer=buf)

snd_paddle = make_sound(500, 0.06, 0.25)
snd_brick = make_sound(750, 0.08, 0.3)
snd_lose = make_sound(180, 0.3, 0.4)

font_lg = pygame.font.SysFont(None, 70)
font_md = pygame.font.SysFont(None, 46)

paddle = pygame.Rect(W // 2 - 110, H - 180, 220, 28)
ball_x, ball_y = float(W // 2), float(H // 2)
ball_r = 16
ball_dx, ball_dy = 9.0, -11.0
bricks = []
particles = []
score = 0
level = 1
game_over = False

colors = [(255, 70, 90), (255, 165, 0), (255, 225, 0), (0, 230, 140), (0, 200, 255)]

def build_bricks():
    bricks.clear()
    cols = 6
    rows = 4 + min(level, 4)
    gap = 12
    bw = (W - (cols + 1) * gap) // cols
    bh = 44
    for r in range(rows):
        for c in range(cols):
            rect = pygame.Rect(gap + c * (bw + gap), 130 + r * (bh + gap), bw, bh)
            bricks.append((rect, colors[r % len(colors)]))

def reset_ball():
    global ball_x, ball_y, ball_dx, ball_dy
    ball_x, ball_y = float(W // 2), float(H // 2 + 80)
    ball_dx = random.choice([-9.0, 9.0])
    ball_dy = -11.0 - level

build_bricks()

running = True
while running:
    screen.fill((12, 16, 30))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION):
            if not game_over:
                paddle.centerx = max(110, min(W - 110, int(event.x * W)))
            elif event.type == pygame.FINGERDOWN:
                score = 0
                level = 1
                game_over = False
                build_bricks()
                reset_ball()

    if not game_over:
        ball_x += ball_dx
        ball_y += ball_dy

        if ball_x - ball_r <= 0 or ball_x + ball_r >= W:
            ball_dx *= -1
        if ball_y - ball_r <= 0:
            ball_dy *= -1

        ball_rect = pygame.Rect(int(ball_x - ball_r), int(ball_y - ball_r), ball_r * 2, ball_r * 2)

        if ball_rect.colliderect(paddle) and ball_dy > 0:
            offset = (ball_x - paddle.centerx) / (paddle.width / 2)
            ball_dx = offset * 13
            ball_dy = -abs(ball_dy)
            snd_paddle.play()

        for b in bricks[:]:
            if ball_rect.colliderect(b[0]):
                bricks.remove(b)
                ball_dy *= -1
                score += 10
                snd_brick.play()
                for _ in range(12):
                    particles.append([b[0].centerx, b[0].centery, random.uniform(-5, 5), random.uniform(-5, 5), 20, b[1]])
                break

        if not bricks:
            level += 1
            build_bricks()
            reset_ball()

        if ball_y > H:
            snd_lose.play()
            game_over = True

        pygame.draw.rect(screen, (0, 225, 255), paddle, border_radius=14)
        pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(ball_y)), ball_r)

        for rect, col in bricks:
            pygame.draw.rect(screen, col, rect, border_radius=10)

        s_txt = font_md.render(f"Score: {score}", True, (255, 255, 255))
        l_txt = font_md.render(f"Level: {level}", True, (0, 225, 255))
        screen.blit(s_txt, (35, 50))
        screen.blit(l_txt, (W - l_txt.get_width() - 35, 50))
    else:
        over = font_lg.render("GAME OVER", True, (255, 70, 90))
        sc = font_md.render(f"Final Score: {score}", True, (255, 255, 255))
        tap = font_md.render("Tap to Play Again", True, (0, 225, 255))
        screen.blit(over, (W // 2 - over.get_width() // 2, H // 2 - 90))
        screen.blit(sc, (W // 2 - sc.get_width() // 2, H // 2))
        screen.blit(tap, (W // 2 - tap.get_width() // 2, H // 2 + 80))

    for pt in particles[:]:
        pt[0] += pt[2]
        pt[1] += pt[3]
        pt[4] -= 1
        if pt[4] <= 0:
            particles.remove(pt)
        else:
            pygame.draw.circle(screen, pt[5], (int(pt[0]), int(pt[1])), 5)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
