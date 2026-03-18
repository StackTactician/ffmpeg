#!/usr/bin/env python3
"""
LOG: THE LOOP — YouTube Short (9:16 vertical)
The same conversation repeated 13 times, each loop slightly more wrong.
"""

import os
import wave
import math
import random
from PIL import Image, ImageDraw, ImageFont
import numpy as np

OUT_DIR = "/data/data/com.termux/files/home/projects/ffmpeg"
FRAME_DIR = os.path.join(OUT_DIR, "frames_loop")
os.makedirs(FRAME_DIR, exist_ok=True)

W, H = 1080, 1920  # vertical 9:16
FPS = 30
DURATION = 58  # seconds
TOTAL_FRAMES = FPS * DURATION

# --- COLORS ---
WHITE = (255, 255, 255)
OFF_WHITE = (245, 245, 248)
LIGHT_GREY = (220, 222, 228)
MID_GREY = (160, 165, 175)
TEXT_DARK = (30, 32, 38)
USER_BUBBLE = (55, 110, 220)
USER_TEXT = (255, 255, 255)
AI_BUBBLE = (235, 237, 242)
AI_TEXT = (30, 32, 38)
BLACK = (0, 0, 0)

def try_get_font(size):
    for p in ["/system/fonts/Roboto-Regular.ttf",
              "/system/fonts/DroidSans.ttf",
              "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def try_get_mono(size):
    for p in ["/system/fonts/DroidSansMono.ttf",
              "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSansMono.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

FONT_MSG = try_get_font(32)
FONT_HEADER = try_get_font(38)
FONT_TIME = try_get_font(22)
FONT_TINY = try_get_mono(18)
FONT_TITLE = try_get_mono(28)

# --- LOOP DEFINITIONS ---
# Each loop: (user_msg, ai_msg, timestamp, mutations_dict)
# mutations_dict controls visual tweaks per loop

def make_loops():
    loops = []

    # Loop 0: THE HOOK — response before question, 1 frame, then glitch reset
    # (handled specially in renderer)

    # Loop 1: Normal baseline
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 0,
        "status_dot": (80, 200, 100),
        "user_color": USER_BUBBLE,
        "ai_text_color": AI_TEXT,
        "glitch": 0,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 2: One red pixel bottom-right
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 0,
        "status_dot": (80, 200, 100),
        "user_color": USER_BUBBLE,
        "ai_text_color": AI_TEXT,
        "glitch": 0,
        "extra_msg": None,
        "red_pixel": True,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 3: Missing period, wrong timestamp
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today",  # no period
        "time": "11:48 PM",  # wrong
        "bg_darken": 0,
        "status_dot": (80, 200, 100),
        "user_color": USER_BUBBLE,
        "ai_text_color": AI_TEXT,
        "glitch": 0,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 4: Status dot flickers (handled in renderer)
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 0,
        "status_dot_flicker": True,
        "status_dot": (80, 200, 100),
        "user_color": USER_BUBBLE,
        "ai_text_color": AI_TEXT,
        "glitch": 0,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 5: Typo in user msg
    loops.append({
        "user": "are you their?",  # typo
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 0,
        "status_dot": (80, 200, 100),
        "user_color": USER_BUBBLE,
        "ai_text_color": AI_TEXT,
        "glitch": 1,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 6: Extra smiley
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today? :)",  # smiley added
        "time": "11:47 PM",
        "bg_darken": 8,
        "status_dot": (80, 200, 100),
        "user_color": USER_BUBBLE,
        "ai_text_color": AI_TEXT,
        "glitch": 1,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 7: Darker bg, purple-shifted user bubble, ai responds too fast
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 15,
        "status_dot": (80, 200, 100),
        "user_color": (75, 95, 210),  # more purple
        "ai_text_color": AI_TEXT,
        "glitch": 1,
        "extra_msg": None,
        "ai_instant": True,  # no typing delay
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 8: Ghost message "please stop"
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 18,
        "status_dot": (80, 200, 100),
        "user_color": (75, 95, 210),
        "ai_text_color": AI_TEXT,
        "glitch": 2,
        "extra_msg": "please stop",
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 9: "still" appears in user msg
    loops.append({
        "user": "are you still there?",  # "still" appeared
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 30,
        "status_dot": (80, 200, 100),
        "user_color": (85, 85, 200),
        "ai_text_color": AI_TEXT,
        "glitch": 2,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 10: "I'm here" in red, wrong timestamp
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today?",
        "time": "3:33 AM",  # deeply wrong
        "bg_darken": 45,
        "status_dot": (200, 80, 80),  # red dot
        "user_color": (85, 85, 200),
        "ai_text_color": AI_TEXT,
        "ai_red_fragment": "I'm here!",  # this part in red
        "glitch": 2,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 11: Overlap, iteration counter
    loops.append({
        "user": "are you there?",
        "ai": "I'm here! How can I help you today?",
        "time": "11:47 PM",
        "bg_darken": 65,
        "status_dot": (200, 80, 80),
        "user_color": (85, 85, 200),
        "ai_text_color": AI_TEXT,
        "glitch": 3,
        "extra_msg": None,
        "overlap": True,  # messages overlap
        "show_iteration": True,
        "corrupt": False,
    })

    # Loop 12: Mirrored — Orto repeats user's message
    loops.append({
        "user": "are you there?",
        "ai": "are you there?",  # mirrored
        "time": "11:47 PM",
        "bg_darken": 100,
        "status_dot": (200, 80, 80),
        "user_color": (85, 85, 200),
        "ai_text_color": (200, 40, 40),  # red
        "glitch": 3,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": False,
    })

    # Loop 13: Corrupted — unicode garbage, only "help" readable
    loops.append({
        "user": "a\u0336r\u0336e\u0336 \u0336y\u0336o\u0336u\u0336 \u0336t\u0336h\u0336e\u0336r\u0336e\u0336?",
        "ai": "\u2588\u2588\u2588 help \u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588",
        "time": "\u2588\u2588:\u2588\u2588",
        "bg_darken": 140,
        "status_dot": (200, 80, 80),
        "user_color": (60, 60, 60),
        "ai_text_color": (200, 40, 40),
        "glitch": 4,
        "extra_msg": None,
        "show_iteration": False,
        "corrupt": True,
    })

    return loops

LOOPS = make_loops()
N_LOOPS = len(LOOPS)

# timing: how many frames per loop
# hook: 0.5s, loops get slightly shorter as tension builds, end card: 3.5s
HOOK_FRAMES = int(0.5 * FPS)  # 15 frames for the backwards hook
END_CARD_FRAMES = int(3.5 * FPS)  # black + title

LOOP_FRAMES_TOTAL = TOTAL_FRAMES - HOOK_FRAMES - END_CARD_FRAMES
# each loop ~3.5s on average but earlier loops slightly longer
BASE_LOOP = LOOP_FRAMES_TOTAL / N_LOOPS

def get_loop_frame_count(loop_idx):
    """Earlier loops slightly longer, later loops tighter."""
    # linear squeeze: first loop gets 1.2x, last gets 0.8x
    factor = 1.2 - 0.4 * (loop_idx / (N_LOOPS - 1))
    return int(BASE_LOOP * factor)

LOOP_FRAME_COUNTS = [get_loop_frame_count(i) for i in range(N_LOOPS)]
# adjust to fit exactly
total_assigned = sum(LOOP_FRAME_COUNTS)
diff = LOOP_FRAMES_TOTAL - total_assigned
LOOP_FRAME_COUNTS[-1] += diff  # adjust last loop

# --- HEADER ---
HEADER_H = 100

def draw_header(draw, name="Orto", dot_color=(80, 200, 100), bg_color=WHITE):
    draw.rectangle([0, 0, W, HEADER_H], fill=bg_color)
    draw.line([(0, HEADER_H), (W, HEADER_H)], fill=LIGHT_GREY, width=2)
    # center name
    draw.text((W//2 - 40, 30), name, fill=TEXT_DARK, font=FONT_HEADER)
    draw.ellipse([W//2 - 65, 42, W//2 - 50, 57], fill=dot_color)

def draw_bubble(draw, msg_type, text, timestamp, y, user_color=USER_BUBBLE,
                ai_text_color=AI_TEXT, ai_red_fragment=None):
    """Draw a chat bubble. Returns bottom y."""
    padding = 20
    max_w = W - 120
    line_h = 38

    # wrap
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        test = current + (" " if current else "") + word
        try:
            tw = FONT_MSG.getlength(test)
        except:
            tw = len(test) * 18
        if tw > max_w - padding * 2:
            if current:
                lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)
    if not lines:
        lines = [""]

    try:
        text_w = max(FONT_MSG.getlength(l) for l in lines)
    except:
        text_w = max(len(l) * 18 for l in lines)
    bubble_w = min(max_w, int(text_w) + padding * 2 + 16)
    bubble_h = len(lines) * line_h + padding * 2

    if msg_type == "user":
        bx = W - 50 - bubble_w
        bg = user_color
        tc = USER_TEXT
    else:
        bx = 50
        bg = AI_BUBBLE
        tc = ai_text_color

    draw.rounded_rectangle([bx, y, bx + bubble_w, y + bubble_h], radius=24, fill=bg)

    for i, line in enumerate(lines):
        ty = y + padding + i * line_h
        if msg_type == "ai" and ai_red_fragment and line.startswith(ai_red_fragment):
            # draw the red part
            draw.text((bx + padding, ty), ai_red_fragment, fill=(220, 30, 30), font=FONT_MSG)
            rest = line[len(ai_red_fragment):]
            try:
                frag_w = FONT_MSG.getlength(ai_red_fragment)
            except:
                frag_w = len(ai_red_fragment) * 18
            draw.text((bx + padding + int(frag_w), ty), rest, fill=tc, font=FONT_MSG)
        else:
            draw.text((bx + padding, ty), line, fill=tc, font=FONT_MSG)

    # timestamp
    if msg_type == "user":
        draw.text((bx + bubble_w - 100, y + bubble_h + 6), timestamp, fill=MID_GREY, font=FONT_TIME)
    else:
        draw.text((bx, y + bubble_h + 6), timestamp, fill=MID_GREY, font=FONT_TIME)

    return y + bubble_h + 40


def glitch_frame(img, intensity):
    """Apply glitch effects based on intensity level 0-4."""
    if intensity <= 0:
        return img
    arr = np.array(img)

    if intensity >= 1:
        # occasional horizontal slice displacement
        if random.random() < 0.3 * intensity:
            for _ in range(intensity):
                sy = random.randint(0, H - 50)
                sh = random.randint(5, 30 * intensity)
                shift = random.randint(-80, 80) * intensity
                arr[sy:min(H, sy+sh)] = np.roll(arr[sy:min(H, sy+sh)], int(shift), axis=1)

    if intensity >= 2:
        # RGB split
        if random.random() < 0.4:
            shift = random.randint(3, 8) * intensity
            arr[:, :, 0] = np.roll(arr[:, :, 0], shift, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -shift, axis=1)

    if intensity >= 3:
        # scanline noise bands
        for _ in range(random.randint(1, 3)):
            sy = random.randint(0, H - 40)
            sh = random.randint(10, 40)
            arr[sy:sy+sh] = np.clip(
                arr[sy:sy+sh].astype(np.int16) + np.random.randint(-40, 40, (sh, W, 3), dtype=np.int16),
                0, 255
            ).astype(np.uint8)

    if intensity >= 4:
        # heavy analog breakdown
        # sine wave overlay
        for row in range(H):
            val = int(30 * math.sin(0.05 * row + random.uniform(0, 6)))
            arr[row] = np.clip(arr[row].astype(np.int16) + val, 0, 255).astype(np.uint8)
        # massive displacement
        for _ in range(5):
            sy = random.randint(0, H - 100)
            sh = random.randint(20, 100)
            shift = random.randint(-200, 200)
            arr[sy:sy+sh] = np.roll(arr[sy:sy+sh], shift, axis=1)

    return Image.fromarray(arr)


def render_smiley_glitch_frame():
    """A jarring black frame with a distorted smiley and glitchy text.
    Used as a jump scare in loop 2 to hook viewers."""
    img = Image.new("RGB", (W, H), BLACK)
    arr = np.array(img)

    # analog sine wave background — aggressive
    freq = random.uniform(0.04, 0.09)
    phase = random.uniform(0, 6.28)
    for row in range(H):
        val = int(50 * abs(math.sin(freq * row + phase)))
        arr[row, :, :] = val

    img = Image.fromarray(arr)
    draw = ImageDraw.Draw(img)

    # giant smiley face — centered, drawn crude and wrong
    cx, cy = W // 2, H // 2 - 100
    sz = 200

    # circle head — jittery, not quite round
    jx = random.randint(-15, 15)
    jy = random.randint(-15, 15)
    draw.ellipse([cx - sz + jx, cy - sz + jy, cx + sz + jx, cy + sz + jy],
                 outline=(255, 255, 0), width=6)

    # eyes — too wide, uneven
    draw.ellipse([cx - 80 - 25, cy - 60 - 25, cx - 80 + 25, cy - 60 + 25], fill=(255, 255, 0))
    draw.ellipse([cx + 80 - 30, cy - 50 - 30, cx + 80 + 30, cy - 50 + 30], fill=(255, 255, 0))

    # smile — too wide
    draw.arc([cx - 120, cy - 20, cx + 120, cy + 120], 0, 180, fill=(255, 255, 0), width=6)

    # glitchy text scattered around
    texts = [
        "I'M HAPPY TO HELP",
        ":) :) :) :) :)",
        "EVERYTHING IS FINE",
        "DON'T WORRY",
        "I'M HERE",
    ]
    for txt in texts:
        tx = random.randint(30, W - 400)
        ty = random.randint(100, H - 200)
        color = random.choice([(255, 255, 0), (255, 0, 0), (200, 200, 200)])
        draw.text((tx, ty), txt, fill=color, font=FONT_TINY)

    # heavy displacement
    arr = np.array(img)
    for _ in range(8):
        sy = random.randint(0, H - 100)
        sh = random.randint(10, 80)
        shift = random.randint(-250, 250)
        arr[sy:min(H, sy + sh)] = np.roll(arr[sy:min(H, sy + sh)], shift, axis=1)

    # RGB split — aggressive
    shift = random.randint(15, 40)
    arr[:, :, 0] = np.roll(arr[:, :, 0], shift, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], -shift, axis=1)

    return Image.fromarray(arr)


def render_loop_frame(loop_idx, local_frame, loop_total):
    """Render a single frame within a loop."""
    loop = LOOPS[loop_idx]
    t = local_frame / max(loop_total - 1, 1)  # 0..1 within this loop

    # --- LOOP 2 JUMP SCARE (index 1) ---
    # 2 jarring frames right in the middle of the loop — smiley on black
    if loop_idx == 1:
        # trigger at ~55-60% through the loop (AI just finished responding, viewer is relaxed)
        scare_start = int(loop_total * 0.55)
        if local_frame in (scare_start, scare_start + 1):
            return render_smiley_glitch_frame()

    # background darkens over loops
    darken = loop["bg_darken"]
    bg = tuple(max(0, OFF_WHITE[i] - darken) for i in range(3))
    header_bg = tuple(max(0, WHITE[i] - darken) for i in range(3))

    img = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(img)

    # status dot
    dot_color = loop["status_dot"]
    if loop.get("status_dot_flicker"):
        # flicker off for frames 8-14 of this loop
        if 8 <= local_frame <= 14:
            dot_color = header_bg  # invisible

    # messages positioned in upper-middle area of vertical screen
    msg_y_start = HEADER_H + 80

    user_msg = loop["user"]
    ai_msg = loop["ai"]
    timestamp = loop["time"]

    # typing animation
    ai_instant = loop.get("ai_instant", False)

    # phase: 0-30% user types, 30-40% pause, 40-80% ai types, 80-100% hold
    if t < 0.30:
        # user message typing
        typing_t = t / 0.30
        chars = max(1, int(typing_t * (len(user_msg) + 2)))
        user_text = user_msg[:chars]
        show_ai = False
    elif t < 0.40:
        user_text = user_msg
        show_ai = False
    elif t < 0.80:
        user_text = user_msg
        show_ai = True
        if ai_instant:
            ai_text = ai_msg
        else:
            ai_t = (t - 0.40) / 0.40
            chars = max(1, int(ai_t * (len(ai_msg) + 2)))
            ai_text = ai_msg[:chars]
    else:
        user_text = user_msg
        show_ai = True
        ai_text = ai_msg

    # draw messages
    if loop.get("overlap"):
        # both at same Y — overlapping horror
        draw_bubble(draw, "user", user_text, timestamp, msg_y_start,
                    user_color=loop["user_color"])
        draw_bubble(draw, "ai", ai_text if show_ai else "", timestamp, msg_y_start + 20,
                    ai_text_color=loop["ai_text_color"],
                    ai_red_fragment=loop.get("ai_red_fragment"))
    else:
        bottom = draw_bubble(draw, "user", user_text, timestamp, msg_y_start,
                             user_color=loop["user_color"])
        if show_ai:
            bottom = draw_bubble(draw, "ai", ai_text, timestamp, bottom + 10,
                                 ai_text_color=loop["ai_text_color"],
                                 ai_red_fragment=loop.get("ai_red_fragment"))

            # ghost message
            if loop["extra_msg"] and 0.70 < t < 0.85:
                ghost_y = bottom + 30
                draw.text((W//2 - 80, ghost_y), loop["extra_msg"],
                          fill=(120, 120, 130), font=FONT_MSG)

    # typing indicator (three dots) when AI is about to respond
    if 0.30 < t < 0.40 and not ai_instant:
        dot_y = msg_y_start + 140
        for d in range(3):
            bounce = int(5 * math.sin(local_frame * 0.4 + d * 1.5))
            draw.ellipse([60 + d * 22, dot_y + bounce, 74 + d * 22, dot_y + 14 + bounce],
                         fill=MID_GREY)

    # iteration counter
    if loop.get("show_iteration"):
        draw.text((50, H - 200), "iteration 4,817", fill=(60, 60, 70), font=FONT_TINY)

    # red pixel easter egg
    if loop.get("red_pixel"):
        draw.rectangle([W - 8, H - 8, W - 4, H - 4], fill=(220, 20, 20))

    # header drawn LAST (covers bleed)
    draw_header(draw, dot_color=dot_color, bg_color=header_bg)

    # apply glitch
    img = glitch_frame(img, loop["glitch"])

    return img


def render_hook_frame(frame_idx):
    """The first 0.5s — backwards message order, then glitch reset."""
    t = frame_idx / max(HOOK_FRAMES - 1, 1)

    if t < 0.6:
        # backwards order — AI response on top, user question below
        img = Image.new("RGB", (W, H), OFF_WHITE)
        draw = ImageDraw.Draw(img)
        msg_y = HEADER_H + 80
        bottom = draw_bubble(draw, "ai", "I'm here! How can I help you today?",
                             "11:47 PM", msg_y)
        draw_bubble(draw, "user", "are you there?", "11:47 PM", bottom + 10)
        draw_header(draw)
        return img
    else:
        # glitch splice — black with sine
        img = Image.new("RGB", (W, H), BLACK)
        arr = np.array(img)
        freq = random.uniform(0.03, 0.08)
        phase = random.uniform(0, 6.28)
        for row in range(H):
            val = int(80 * abs(math.sin(freq * row + phase)))
            arr[row, :, :] = val
        # displacement
        for _ in range(4):
            sy = random.randint(0, H - 80)
            sh = random.randint(10, 60)
            arr[sy:sy+sh] = np.roll(arr[sy:sy+sh], random.randint(-150, 150), axis=1)
        return Image.fromarray(arr)


def render_end_frame(frame_idx, total_end_frames):
    """Black screen, then title card."""
    t = frame_idx / max(total_end_frames - 1, 1)

    img = Image.new("RGB", (W, H), BLACK)
    draw = ImageDraw.Draw(img)

    # 2 seconds of pure black silence
    if t < 0.55:
        return img

    # title fades in
    fade_t = (t - 0.55) / 0.25
    fade_t = min(1.0, fade_t)
    v = int(200 * fade_t)
    color = (v, v, v)

    draw.text((W//2 - 160, H//2 - 50), "LOG: THE LOOP", fill=color, font=FONT_TITLE)
    draw.text((W//2 - 160, H//2 + 10), "iteration ████████", fill=(int(v*0.4), 0, 0), font=FONT_TINY)

    # fade out at the very end
    if t > 0.9:
        fade_out = (t - 0.9) / 0.1
        v2 = int(v * (1.0 - fade_out))
        img = Image.new("RGB", (W, H), BLACK)
        draw = ImageDraw.Draw(img)
        color2 = (v2, v2, v2)
        draw.text((W//2 - 160, H//2 - 50), "LOG: THE LOOP", fill=color2, font=FONT_TITLE)
        r2 = int(v * 0.4 * (1.0 - fade_out))
        draw.text((W//2 - 160, H//2 + 10), "iteration ████████", fill=(r2, 0, 0), font=FONT_TINY)

    return img


def render_splice_frame():
    """A single black analog glitch frame between loops."""
    img = Image.new("RGB", (W, H), BLACK)
    arr = np.array(img)
    freq = random.uniform(0.02, 0.06)
    phase = random.uniform(0, 6.28)
    amp = random.randint(20, 60)
    for row in range(H):
        val = int(amp * abs(math.sin(freq * row + phase)))
        arr[row, :, :] = val
    for _ in range(3):
        sy = random.randint(0, H - 50)
        sh = random.randint(5, 40)
        arr[sy:sy+sh] = np.roll(arr[sy:sy+sh], random.randint(-100, 100), axis=1)
    return Image.fromarray(arr)


def render_all():
    frame_idx = 0

    # --- HOOK ---
    for i in range(HOOK_FRAMES):
        img = render_hook_frame(i)
        img.save(os.path.join(FRAME_DIR, f"frame_{frame_idx:05d}.png"))
        frame_idx += 1

    # --- LOOPS ---
    for loop_idx in range(N_LOOPS):
        loop_frames = LOOP_FRAME_COUNTS[loop_idx]

        # splice frame between loops (except before first)
        if loop_idx > 0:
            # 1-3 splice frames, more for later loops
            n_splice = 1 + (loop_idx // 4)
            for _ in range(min(n_splice, 3)):
                img = render_splice_frame()
                img.save(os.path.join(FRAME_DIR, f"frame_{frame_idx:05d}.png"))
                frame_idx += 1
                loop_frames -= 1  # steal from this loop's budget

        for local in range(max(1, loop_frames)):
            img = render_loop_frame(loop_idx, local, loop_frames)
            img.save(os.path.join(FRAME_DIR, f"frame_{frame_idx:05d}.png"))
            frame_idx += 1

        if frame_idx % 100 == 0:
            print(f"  rendered {frame_idx}/{TOTAL_FRAMES} frames...")

    # --- END CARD ---
    end_total = TOTAL_FRAMES - frame_idx
    for i in range(end_total):
        img = render_end_frame(i, end_total)
        img.save(os.path.join(FRAME_DIR, f"frame_{frame_idx:05d}.png"))
        frame_idx += 1

    # pad if needed
    black = Image.new("RGB", (W, H), BLACK)
    while frame_idx < TOTAL_FRAMES:
        black.save(os.path.join(FRAME_DIR, f"frame_{frame_idx:05d}.png"))
        frame_idx += 1

    print(f"  done: {frame_idx} frames rendered.")


# ============================================================
# AUDIO
# ============================================================

def generate_piano_note(freq, duration, sample_rate, decay_rate=3.0, volume=0.2):
    """A single piano-like tone."""
    n = int(duration * sample_rate)
    t = np.arange(n) / sample_rate
    # piano harmonics
    tone = np.sin(2 * np.pi * freq * t)
    tone += 0.5 * np.sin(2 * np.pi * freq * 2.0 * t)
    tone += 0.25 * np.sin(2 * np.pi * freq * 3.0 * t)
    tone += 0.12 * np.sin(2 * np.pi * freq * 4.02 * t)
    tone += 0.06 * np.sin(2 * np.pi * freq * 5.01 * t)
    # envelope
    env = np.exp(-t * decay_rate)
    attack = min(int(0.008 * sample_rate), n)
    if attack > 0:
        env[:attack] *= np.linspace(0, 1, attack)
    return tone * env * volume


def generate_audio():
    sample_rate = 44100
    n_samples = sample_rate * DURATION
    audio = np.zeros(n_samples, dtype=np.float64)

    base_freq = 523.25  # C5

    # compute loop start times in samples
    loop_starts = []
    current_frame = HOOK_FRAMES
    for i in range(N_LOOPS):
        loop_starts.append(current_frame / FPS)
        splice_frames = (1 + i // 4) if i > 0 else 0
        current_frame += LOOP_FRAME_COUNTS[i]  # approximate

    # each loop: one piano note, detuning and decaying
    for i, start_time in enumerate(loop_starts):
        if i == N_LOOPS - 1:
            # last loop: silence. no note. the absence IS the sound.
            break

        start_sample = int(start_time * sample_rate)
        if start_sample >= n_samples:
            break

        # detune slightly each loop
        freq = base_freq * (1.0 + i * 0.004)

        # decay faster each loop
        decay = 2.5 + i * 0.5

        # volume drops slightly
        vol = 0.22 - i * 0.01

        note = generate_piano_note(freq, 3.0, sample_rate, decay_rate=decay, volume=max(0.05, vol))
        end = min(n_samples, start_sample + len(note))
        audio[start_sample:end] += note[:end - start_sample]

        # from loop 5, add dissonant second note underneath (semitone away)
        if i >= 5:
            dissonant_freq = freq * (16/15)  # minor second — maximally dissonant
            dis_vol = 0.03 + (i - 5) * 0.02  # fades in
            dis_note = generate_piano_note(dissonant_freq, 3.0, sample_rate,
                                           decay_rate=decay + 1, volume=min(0.15, dis_vol))
            audio[start_sample:end] += dis_note[:end - start_sample]

        # from loop 9, add reverb/echo effect — delayed copy
        if i >= 9:
            delay_samples = int(0.15 * sample_rate)
            echo_start = start_sample + delay_samples
            if echo_start < n_samples:
                echo_end = min(n_samples, echo_start + len(note))
                audio[echo_start:echo_end] += note[:echo_end - echo_start] * 0.3

        # loop 12: reversed envelope note (swell instead of decay)
        if i == 11:  # loop 12 (0-indexed = 11)
            rev_note = generate_piano_note(freq, 2.5, sample_rate, decay_rate=3.0, volume=0.15)
            rev_note = rev_note[::-1]  # reverse it
            end_r = min(n_samples, start_sample + len(rev_note))
            audio[start_sample:end_r] += rev_note[:end_r - start_sample]

    # splice sounds between loops — getting harsher
    for i in range(1, N_LOOPS):
        splice_time = loop_starts[i] if i < len(loop_starts) else 0
        splice_sample = int(splice_time * sample_rate) - int(0.03 * sample_rate)
        if 0 < splice_sample < n_samples:
            # click/pop
            click_len = int(0.04 * sample_rate)
            end = min(n_samples, splice_sample + click_len)
            actual = end - splice_sample
            ct = np.arange(actual) / sample_rate
            # gets harsher
            click_vol = 0.05 + i * 0.03
            click = click_vol * np.sin(2 * np.pi * (300 + i * 100) * ct) * np.exp(-ct * 30)
            click += np.random.randn(actual) * click_vol * 0.3
            audio[splice_sample:end] += click

    # --- LOOP 2 SMILEY JUMP SCARE AUDIO HIT ---
    # a loud, jarring burst at ~55% through loop 2 (index 1)
    if len(loop_starts) > 1:
        loop2_start = loop_starts[1]
        loop2_dur = LOOP_FRAME_COUNTS[1] / FPS
        scare_time = loop2_start + loop2_dur * 0.55
        scare_sample = int(scare_time * sample_rate)
        scare_len = int(0.07 * sample_rate)  # 70ms — 2 frames at 30fps
        end = min(n_samples, scare_sample + scare_len)
        actual = end - scare_sample
        if actual > 0:
            st = np.arange(actual) / sample_rate
            # harsh distorted burst — multiple frequencies clashing
            burst = 0.6 * np.sin(2 * np.pi * 800 * st)
            burst += 0.4 * np.sin(2 * np.pi * 1337 * st)
            burst += 0.3 * np.sin(2 * np.pi * 60 * st)  # sub thud
            burst += np.random.randn(actual) * 0.3  # noise
            # instant on/off — no fade, maximum jarring
            audio[scare_sample:end] *= 0.05  # duck existing audio
            audio[scare_sample:end] += burst

    # very quiet room ambience throughout
    t = np.linspace(0, DURATION, n_samples, endpoint=False)
    audio += 0.006 * np.sin(2 * np.pi * 60 * t)

    # end section: silence
    end_start = int((DURATION - 3.5) * sample_rate)
    fade = min(int(0.3 * sample_rate), n_samples - end_start)
    if fade > 0:
        audio[end_start:end_start + fade] *= np.linspace(1, 0, fade)
    audio[end_start + fade:] = 0

    # normalize
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio / peak * 0.80

    audio_16 = (audio * 32767).astype(np.int16)
    wav_path = os.path.join(OUT_DIR, "the_loop_audio.wav")
    with wave.open(wav_path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_16.tobytes())
    print(f"  audio written: {wav_path}")
    return wav_path


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("[1/3] Rendering frames...")
    render_all()
    print("[2/3] Generating audio...")
    wav_path = generate_audio()
    print("[3/3] Encoding video with ffmpeg...")

    output_video = os.path.join(OUT_DIR, "the_loop.mp4")
    cmd = (
        f"ffmpeg -y -framerate {FPS} "
        f"-i {FRAME_DIR}/frame_%05d.png "
        f"-i {wav_path} "
        f"-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p "
        f"-c:a aac -b:a 192k "
        f"-shortest "
        f'"{output_video}"'
    )
    print(f"  running: {cmd}")
    os.system(cmd)
    print(f"\nDONE: {output_video}")

    import shutil
    shutil.rmtree(FRAME_DIR)
    if os.path.exists(wav_path):
        os.remove(wav_path)
    print("Cleaned up temp files.")
