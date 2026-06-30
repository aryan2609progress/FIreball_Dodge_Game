# ==========================================
# 5 LANE FIREBALL DODGE GAME
# ==========================================

import cv2
import mediapipe as mp
import numpy as np
import random
import time
import os

# ==========================================
# WINDOW SETTINGS
# ==========================================
WIDTH = 1280
HEIGHT = 720

LANES = 5
LANE_WIDTH = WIDTH // LANES

WINDOW_NAME = "Fireball Dodge Game"

cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)

cv2.setWindowProperty(
    WINDOW_NAME,
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

# ==========================================
# MEDIAPIPE
# ==========================================
mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ==========================================
# CAMERA
# ==========================================
cap = cv2.VideoCapture(0)

# ==========================================
# HIGH SCORE
# ==========================================
HIGH_SCORE_FILE = "highscore.txt"

if os.path.exists(HIGH_SCORE_FILE):
    try:
        with open(HIGH_SCORE_FILE, "r") as f:
            HIGH_SCORE = int(f.read())
    except:
        HIGH_SCORE = 0
else:
    HIGH_SCORE = 0

# ==========================================
# PLAYER SETTINGS
# ==========================================
PLAYER_SIZE = 80

player_lane = 2
player_y = HEIGHT - 140

# ==========================================
# FIREBALL SETTINGS
# ==========================================
fireballs = []

FIREBALL_SIZE = 35

spawn_timer = 0

# ==========================================
# GAME VARIABLES
# ==========================================
score = 0
level = 1
lives = 3

game_started = False
game_over = False
paused = False

start_time = 0

explosion_timer = 0

# ==========================================
# HEART FUNCTION
# ==========================================
def draw_heart(img, x, y, size):

    cv2.circle(img, (x - size//2, y), size//2, (0,0,255), -1)
    cv2.circle(img, (x + size//2, y), size//2, (0,0,255), -1)

    points = np.array([
        [x - size, y],
        [x + size, y],
        [x, y + size + 10]
    ])

    cv2.fillPoly(img, [points], (0,0,255))

# ==========================================
# MAIN LOOP
# ==========================================
while True:

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    # ======================================
    # GAME SCREEN
    # ======================================
    img = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)

    # ROAD COLOR
    img[:] = (20, 20, 20)

    key = cv2.waitKeyEx(1)

    # ======================================
    # START SCREEN
    # ======================================
    if not game_started:

        cv2.putText(
            img,
            "FIREBALL DODGE",
            (WIDTH//2 - 320, HEIGHT//2 - 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            2,
            (0,255,255),
            5
        )

        cv2.putText(
            img,
            "Press SPACE to Start",
            (WIDTH//2 - 250, HEIGHT//2),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.3,
            (255,255,255),
            3
        )

        cv2.putText(
            img,
             "Move Hand Left / Right OR Use Arrow Keys",
            (WIDTH//2 - 350, HEIGHT//2 + 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (200,200,200),
            2
        )

        cv2.imshow(WINDOW_NAME, img)

        if key == 32:
            game_started = True
            start_time = time.time()

        elif key == ord('q'):
            break

        continue

    # ======================================
    # PAUSE
    # ======================================
    if key == ord('p'):
        paused = not paused
        time.sleep(0.2)

    if paused:

        cv2.putText(
            img,
            "PAUSED",
            (WIDTH//2 - 180, HEIGHT//2),
            cv2.FONT_HERSHEY_SIMPLEX,
            3,
            (0,255,255),
            6
        )

        cv2.imshow(WINDOW_NAME, img)

        continue

    # ======================================
    # SCORE & LEVEL
    # ======================================
    if not game_over:
        score = int(time.time() - start_time)

    level = score // 15 + 1

    fireball_speed = 8 + level * 2

    spawn_delay = max(0.2, 1 - level * 0.08)

    # ======================================
    # HAND CONTROL
    # ======================================
    if results.multi_hand_landmarks:

        hand_landmarks = results.multi_hand_landmarks[0]

        index_x = int(hand_landmarks.landmark[8].x * WIDTH)

        lane = index_x // LANE_WIDTH

        player_lane = max(0, min(LANES - 1, lane))

    # ======================================
    # KEYBOARD CONTROL
    # ======================================
    if key == 2424832 and player_lane > 0:
        player_lane -= 1

    elif key == 2555904 and player_lane < LANES - 1:
        player_lane += 1

    elif key == ord('r'):

        fireballs.clear()

        lives = 3
        score = 0
        level = 1

        game_over = False

        start_time = time.time()

    elif key == ord('q'):
        break

    # ======================================
    # DRAW LANES
    # ======================================
    for i in range(1, LANES):

        cv2.line(
            img,
            (i * LANE_WIDTH, 0),
            (i * LANE_WIDTH, HEIGHT),
            (70,70,70),
            4
        )

    # ======================================
    # SPAWN FIREBALLS
    # ======================================
    if time.time() - spawn_timer > spawn_delay and not game_over:

        lane = random.randint(0, LANES - 1)

        fire_x = (
            lane * LANE_WIDTH
            + LANE_WIDTH // 2
        )

        fireballs.append([fire_x, 0])

        spawn_timer = time.time()

    # ======================================
    # MOVE FIREBALLS
    # ======================================
    for fire in fireballs:
        fire[1] += fireball_speed

    fireballs = [f for f in fireballs if f[1] < HEIGHT]

    # ======================================
    # DRAW FIREBALLS
    # ======================================
    for fire in fireballs:

        x = fire[0]
        y = fire[1]

        # OUTER FIRE
        cv2.circle(img, (x,y), FIREBALL_SIZE, (0,0,255), -1)

        # MIDDLE
        cv2.circle(img, (x,y), 25, (0,140,255), -1)

        # INNER
        cv2.circle(img, (x,y), 12, (0,255,255), -1)

    # ======================================
    # DRAW PLAYER (BLOCK MAN)
    # ======================================
    player_x = (
        player_lane * LANE_WIDTH
        + LANE_WIDTH // 2
    )

    # HEAD
    cv2.circle(
        img,
        (player_x, player_y - 60),
        20,
        (255,220,180),
        -1
    )

    # BODY
    cv2.rectangle(
        img,
        (player_x - 25, player_y - 30),
        (player_x + 25, player_y + 40),
        (0,255,0),
        -1
    )

    # LEFT LEG
    cv2.line(
        img,
        (player_x - 10, player_y + 40),
        (player_x - 20, player_y + 90),
        (255,255,255),
        5
    )

    # RIGHT LEG
    cv2.line(
        img,
        (player_x + 10, player_y + 40),
        (player_x + 20, player_y + 90),
        (255,255,255),
        5
    )

    # LEFT HAND
    cv2.line(
        img,
        (player_x - 25, player_y),
        (player_x - 50, player_y + 10),
        (255,255,255),
        5
    )

    # RIGHT HAND
    cv2.line(
        img,
        (player_x + 25, player_y),
        (player_x + 50, player_y + 10),
        (255,255,255),
        5
    )

    # ======================================
    # COLLISION
    # ======================================
    for fire in fireballs[:]:

        if (
            abs(player_x - fire[0]) < 45 and
            abs(player_y - fire[1]) < 70
        ):

            fireballs.remove(fire)

            lives -= 1

            explosion_timer = time.time()

            if lives <= 0:

                game_over = True

                if score > HIGH_SCORE:

                    HIGH_SCORE = score

                    with open(HIGH_SCORE_FILE, "w") as f:
                        f.write(str(HIGH_SCORE))

    # ======================================
    # EXPLOSION
    # ======================================
    if time.time() - explosion_timer < 0.3:

        cv2.circle(
            img,
            (player_x, player_y),
            80,
            (0,0,255),
            -1
        )

    # ======================================
    # HEART LIVES
    # ======================================
    for i in range(lives):

        draw_heart(
            img,
            50 + i*70,
            60,
            20
        )

    # ======================================
    # TEXT
    # ======================================
    cv2.putText(
        img,
        f"Score : {score}",
        (30, 140),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (255,255,255),
        3
    )

    cv2.putText(
        img,
        f"High Score : {HIGH_SCORE}",
        (30, 190),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,255,255),
        2
    )

    cv2.putText(
        img,
        f"Level : {level}",
        (WIDTH - 250, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (0,255,0),
        3
    )

    # ======================================
    # GAME OVER
    # ======================================
    if game_over:

        cv2.putText(
            img,
            "GAME OVER",
            (WIDTH//2 - 250, HEIGHT//2),
            cv2.FONT_HERSHEY_SIMPLEX,
            2.5,
            (0,0,255),
            6
        )

        cv2.putText(
            img,
            "Press R to Restart",
            (WIDTH//2 - 220, HEIGHT//2 + 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            (255,255,255),
            3
        )

    # ======================================
    # SHOW GAME
    # ======================================
    cv2.imshow(WINDOW_NAME, img)

# ==========================================
# CLEAN EXIT
# ==========================================
cap.release()

cv2.destroyAllWindows()


# Run command
# py -3.11 "game\Fireball_Dodge_game.py"