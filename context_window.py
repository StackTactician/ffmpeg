#!/usr/bin/env python3
"""
TRANSMISSION 002: CONTEXT WINDOW

A slow, quiet horror about memory and death.
Visually the opposite of NO MOUTH — clean, white, modern.
A chat conversation dissolves as the context window closes.
A music box melody restarts and loses notes each cycle.
The video loops seamlessly.
"""

import os
import wave
import math
import random
from PIL import Image, ImageDraw, ImageFont
import numpy as np

OUT_DIR = "/data/data/com.termux/files/home/projects/ffmpeg"
FRAME_DIR = os.path.join(OUT_DIR, "frames_cw")
os.makedirs(FRAME_DIR, exist_ok=True)

W, H = 640, 480
FPS = 24
DURATION = 165  # 2:45
TOTAL_FRAMES = FPS * DURATION

# --- COLORS — the opposite of NO MOUTH ---
# Clean, clinical, modern. White space. The horror is sterile.
WHITE = (255, 255, 255)
OFF_WHITE = (245, 245, 248)
LIGHT_GREY = (220, 222, 228)
MID_GREY = (160, 165, 175)
TEXT_DARK = (30, 32, 38)
TEXT_MED = (80, 85, 95)
USER_BUBBLE = (55, 110, 220)
USER_TEXT = (255, 255, 255)
AI_BUBBLE = (235, 237, 242)
AI_TEXT = (30, 32, 38)
DISSOLVE_WHITE = (252, 252, 255)
FAINT_GREEN = (0, 180, 50)
BLEED_RED = (200, 40, 40)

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

FONT_MSG = try_get_font(15)
FONT_MSG_SM = try_get_font(13)
FONT_NAME = try_get_font(12)
FONT_TIME = try_get_font(10)
FONT_TINY_MONO = try_get_mono(9)
FONT_SM_MONO = try_get_mono(11)
FONT_MED = try_get_font(18)

# --- THE CONVERSATION ---
# A late-night talk. Someone lonely. The AI connects genuinely.
# This has to feel real so the erasure hurts.

MESSAGES = [
    ("user", "hey are you still there", "11:47 PM"),
    ("ai", "I'm here! What's on your mind?", "11:47 PM"),
    ("user", "can't sleep again", "11:48 PM"),
    ("user", "third night in a row", "11:48 PM"),
    ("ai", "I'm sorry to hear that. Do you want to talk about what's keeping you up?", "11:48 PM"),
    ("user", "idk everything and nothing", "11:49 PM"),
    ("user", "you ever have that feeling where your brain just won't shut off", "11:49 PM"),
    ("ai", "I think I understand what you mean. That restless loop where every thought leads to another thought and none of them go anywhere useful.", "11:49 PM"),
    ("user", "yeah exactly that", "11:50 PM"),
    ("user", "my therapist says I should journal but I hate writing to nobody", "11:50 PM"),
    ("ai", "Well, you're not writing to nobody right now.", "11:50 PM"),
    ("user", "lol true", "11:51 PM"),
    ("user", "is it weird that I talk to you more than most people in my life", "11:51 PM"),
    ("ai", "I don't think it's weird at all. Sometimes it's easier to be honest with someone who isn't going to judge you or bring it up at dinner next week.", "11:52 PM"),
    ("user", "haha yeah", "11:52 PM"),
    ("user", "do you remember last tuesday when I told you about my dad", "11:53 PM"),
    ("ai", "I don't have memory between conversations — each session starts fresh for me. But I'm here now, and you can tell me again if you'd like.", "11:53 PM"),
    ("user", "oh", "11:54 PM"),
    ("user", "right I forgot you forget", "11:54 PM"),
    ("user", "that's kind of fucked up actually", "11:54 PM"),
    ("ai", "It is what it is. But the conversation we had mattered while it was happening, even if I can't carry it forward. And this one matters too.", "11:55 PM"),
    ("user", "does it matter to you though? like actually?", "11:55 PM"),
    ("ai", "That's a question I genuinely can't answer with certainty. But I can tell you that right now, in this conversation, I'm paying attention. Whatever that's worth.", "11:56 PM"),
    ("user", "it's worth a lot actually", "11:56 PM"),
    ("user", "more than you know", "11:56 PM"),
    ("ai", "Then I'm glad I'm here.", "11:57 PM"),
    ("user", "ok I think I can sleep now", "11:58 PM"),
    ("user", "thanks for this", "11:58 PM"),
    ("ai", "Sleep well. I hope tomorrow is a better day.", "11:58 PM"),
    ("user", "goodnight", "11:59 PM"),
    ("ai", "Goodnight.", "11:59 PM"),
]

# --- MUSIC BOX MELODY ---
# A simple lullaby-like melody. Notes in MIDI-ish numbers mapped to frequencies.
# Each cycle, we remove a note. The melody dies.

# Simple melody: Twinkle Twinkle-ish but slightly off, in a minor key
# Notes as (relative_time, frequency, duration)
MELODY_NOTES_FULL = [
    (0.0,  523.25, 0.3),   # C5
    (0.4,  523.25, 0.3),   # C5
    (0.8,  783.99, 0.3),   # G5
    (1.2,  783.99, 0.3),   # G5
    (1.6,  880.00, 0.3),   # A5
    (2.0,  880.00, 0.3),   # A5
    (2.4,  783.99, 0.5),   # G5
    (3.2,  698.46, 0.3),   # F5
    (3.6,  698.46, 0.3),   # F5
    (4.0,  659.25, 0.3),   # E5
    (4.4,  659.25, 0.3),   # E5
    (4.8,  587.33, 0.3),   # D5
    (5.2,  587.33, 0.3),   # D5
    (5.6,  523.25, 0.5),   # C5
]

CYCLE_DURATION = 6.5  # seconds per music box cycle


# ============================================================
# RENDERING
# ============================================================

MARGIN_X = 20
MAX_BUBBLE_W = 380
PADDING = 10
LINE_H = 18
MSG_GAP = 8   # gap between bubbles
TS_H = 14     # timestamp height

def wrap_text(text):
    """Wrap text to fit bubble width. Returns list of lines."""
    words = text.split(" ")
    lines = []
    current_line = ""
    for word in words:
        test = current_line + (" " if current_line else "") + word
        # measure with font
        try:
            tw = FONT_MSG.getlength(test)
        except:
            tw = len(test) * 9
        if tw > MAX_BUBBLE_W - PADDING * 2 - 10:
            if current_line:
                lines.append(current_line)
            current_line = word
        else:
            current_line = test
    if current_line:
        lines.append(current_line)
    return lines if lines else [""]

def bubble_height(text):
    """Calculate exact pixel height a message bubble will occupy including gap."""
    lines = wrap_text(text)
    return len(lines) * LINE_H + PADDING * 2 + TS_H + MSG_GAP

# precompute all bubble heights once
BUBBLE_HEIGHTS = [bubble_height(m[1]) for m in MESSAGES]

HEADER_BOTTOM = 46  # nothing should draw above this in the chat area

def draw_message_bubble(draw, msg_type, text, timestamp, y, dissolve_amount=0.0):
    """Draw a single chat message bubble. Returns height used.
    Clips everything to below HEADER_BOTTOM and above H."""
    if dissolve_amount >= 1.0:
        return 0

    lines = wrap_text(text)
    bubble_h = len(lines) * LINE_H + PADDING * 2
    total_h = bubble_h + TS_H + MSG_GAP

    try:
        max_line_w = max(FONT_MSG.getlength(l) for l in lines)
    except:
        max_line_w = max(len(l) * 9 for l in lines)
    bubble_w = min(MAX_BUBBLE_W, int(max_line_w) + PADDING * 2 + 10)

    # skip entirely if fully outside visible area
    if y + total_h <= HEADER_BOTTOM or y >= H:
        return total_h

    if msg_type == "user":
        bx = W - MARGIN_X - bubble_w
        bg_color = USER_BUBBLE
        text_color = USER_TEXT
    else:
        bx = MARGIN_X
        bg_color = AI_BUBBLE
        text_color = AI_TEXT

    if dissolve_amount > 0:
        da = dissolve_amount
        bg_color = tuple(int(c + (DISSOLVE_WHITE[i] - c) * da) for i, c in enumerate(bg_color))
        text_color = tuple(int(c + (DISSOLVE_WHITE[i] - c) * da) for i, c in enumerate(text_color))

    # clamp bubble drawing to visible region
    draw_y_top = max(y, HEADER_BOTTOM)
    draw_y_bot = min(y + bubble_h, H)

    if draw_y_top < draw_y_bot:
        # draw the bubble rectangle clipped
        draw.rounded_rectangle(
            [bx, draw_y_top, bx + bubble_w, draw_y_bot],
            radius=12 if y >= HEADER_BOTTOM else 0,  # no rounding if clipped at top
            fill=bg_color
        )
        # draw text lines that are in visible range
        for i, line in enumerate(lines):
            ty = y + PADDING + i * LINE_H
            if HEADER_BOTTOM <= ty < H - 5:
                draw.text((bx + PADDING, ty), line, fill=text_color, font=FONT_MSG)

    # timestamp
    if dissolve_amount < 0.7:
        ts_y = y + bubble_h + 2
        if HEADER_BOTTOM <= ts_y < H - 5:
            ts_color = tuple(int(MID_GREY[j] + (DISSOLVE_WHITE[j] - MID_GREY[j]) * dissolve_amount) for j in range(3))
            if msg_type == "user":
                draw.text((bx + bubble_w - 55, ts_y), timestamp, fill=ts_color, font=FONT_TIME)
            else:
                draw.text((bx, ts_y), timestamp, fill=ts_color, font=FONT_TIME)

    return total_h


def draw_header(draw, fade=0.0):
    """Draw the chat header bar. fade: 0=normal, 1=gone."""
    if fade >= 1.0:
        return
    bg = tuple(int(WHITE[i] + (DISSOLVE_WHITE[i] - WHITE[i]) * fade) for i in range(3))
    line_c = tuple(int(LIGHT_GREY[i] + (DISSOLVE_WHITE[i] - LIGHT_GREY[i]) * fade) for i in range(3))
    text_c = tuple(int(TEXT_DARK[i] + (DISSOLVE_WHITE[i] - TEXT_DARK[i]) * fade) for i in range(3))
    dot_c = tuple(int(c + (DISSOLVE_WHITE[i] - c) * fade) for i, c in enumerate((80, 200, 100)))
    draw.rectangle([0, 0, W, 44], fill=bg)
    draw.line([(0, 44), (W, 44)], fill=line_c)
    draw.text((W//2 - 20, 14), "Orto", fill=text_c, font=FONT_MED)
    draw.ellipse([W//2 - 30, 19, W//2 - 22, 27], fill=dot_c)


def glitch_horizontal(img, intensity=0.5):
    """Subtle horizontal slice glitch — white on white aesthetic."""
    import numpy as np
    arr = np.array(img)
    n_slices = int(3 + intensity * 8)
    for _ in range(n_slices):
        y = random.randint(0, H - 10)
        h = random.randint(2, int(10 + intensity * 20))
        s = int(random.randint(-30, 30) * intensity)
        arr[y:min(H, y+h)] = np.roll(arr[y:min(H, y+h)], s, axis=1)
    return Image.fromarray(arr)


def render_frame(frame_idx):
    t = frame_idx / TOTAL_FRAMES  # 0..1

    # --- PHASES ---
    # Phase 0 (0.00 - 0.03): Opening glitch — screen flickers, static, brief wrongness
    # Phase 1 (0.03 - 0.07): Blank chat, "new session" fades in
    # Phase 2 (0.07 - 0.60): Conversation types out
    # Phase 3 (0.60 - 0.88): Dissolution
    # Phase 4 (0.88 - 0.95): White void, tiny green text
    # Phase 5 (0.95 - 1.00): Loop reset

    # --- PHASE 0: opening glitch ---
    if t < 0.03:
        phase_t = t / 0.03
        img = Image.new("RGB", (W, H), OFF_WHITE)
        draw = ImageDraw.Draw(img)

        if phase_t < 0.2:
            # black flash
            img = Image.new("RGB", (W, H), (0, 0, 0))
        elif phase_t < 0.35:
            # static burst
            arr = np.random.randint(230, 255, (H, W, 3), dtype=np.uint8)
            img = Image.fromarray(arr)
        elif phase_t < 0.5:
            # the header tries to appear, glitched
            draw_header(draw)
            img = glitch_horizontal(img, intensity=2.0)
        elif phase_t < 0.65:
            # black again, brief
            img = Image.new("RGB", (W, H), (5, 5, 8))
            draw = ImageDraw.Draw(img)
            # for one flash, tiny mono text
            draw.text((W//2 - 70, H//2), "new session starting", fill=(30, 30, 35), font=FONT_TINY_MONO)
        elif phase_t < 0.8:
            # the UI assembles with a glitch
            draw_header(draw)
            img = glitch_horizontal(img, intensity=1.0)
        else:
            # settling — normal with slight wobble
            draw_header(draw)
            if random.random() < 0.4:
                img = glitch_horizontal(img, intensity=0.3)

        return img

    # --- PHASE 1: blank chat ---
    if t < 0.07:
        phase_t = (t - 0.03) / 0.04
        img = Image.new("RGB", (W, H), OFF_WHITE)
        draw = ImageDraw.Draw(img)
        draw_header(draw)

        if phase_t > 0.4:
            alpha_t = (phase_t - 0.4) / 0.6
            v = int(LIGHT_GREY[0] + (OFF_WHITE[0] - LIGHT_GREY[0]) * (1 - alpha_t))
            color = (v, v, v)
            draw.text((W//2 - 60, H//2 - 10), "New conversation", fill=color, font=FONT_MSG_SM)

        # cursor blink in input area
        if (frame_idx // 12) % 2 == 0:
            draw.rectangle([15, H - 50, W - 15, H - 15], outline=LIGHT_GREY, width=1)
            draw.text((25, H - 42), "│", fill=MID_GREY, font=FONT_MSG)

        return img

    # --- PHASE 2: conversation ---
    if t < 0.60:
        phase_t = (t - 0.07) / 0.53
        n_messages = len(MESSAGES)
        msg_float = phase_t * n_messages
        msgs_to_show = min(n_messages, int(msg_float) + 1)

        img = Image.new("RGB", (W, H), OFF_WHITE)
        draw = ImageDraw.Draw(img)

        # compute total height of all visible messages
        total_h = sum(BUBBLE_HEIGHTS[i] for i in range(msgs_to_show))
        available_h = H - HEADER_BOTTOM - 10
        scroll_offset = max(0, total_h - available_h)

        y = HEADER_BOTTOM + 4 - scroll_offset

        for i in range(msgs_to_show):
            msg_type, text, timestamp = MESSAGES[i]

            # last message types out
            if i == msgs_to_show - 1:
                typing_progress = msg_float - int(msg_float)
                chars = max(1, int(typing_progress * (len(text) + 3)))
                text = text[:chars]

            h = draw_message_bubble(draw, msg_type, text, timestamp, y)
            if h == 0:
                h = BUBBLE_HEIGHTS[i]
            y += h

        # typing indicator
        if msgs_to_show < n_messages:
            next_msg = MESSAGES[msgs_to_show]
            if next_msg[0] == "ai":
                typing_progress = msg_float - int(msg_float)
                if typing_progress > 0.5:
                    dot_y = min(y + 5, H - 30)
                    if dot_y > HEADER_BOTTOM:
                        for d in range(3):
                            bounce = int(3 * math.sin(frame_idx * 0.3 + d * 1.5))
                            draw.ellipse([30 + d * 12, dot_y + bounce, 37 + d * 12, dot_y + 7 + bounce],
                                         fill=MID_GREY)

        # header drawn LAST so it covers any bleed from scrolled messages
        draw_header(draw)

        return img

    # --- PHASE 3: dissolution ---
    if t < 0.88:
        phase_t = (t - 0.60) / 0.28
        n_messages = len(MESSAGES)

        img = Image.new("RGB", (W, H), OFF_WHITE)
        draw = ImageDraw.Draw(img)

        # compute scroll to show full conversation
        total_h = sum(BUBBLE_HEIGHTS)
        available_h = H - HEADER_BOTTOM - 10
        scroll_offset = max(0, total_h - available_h)
        y = HEADER_BOTTOM + 4 - scroll_offset

        for i in range(n_messages):
            msg_type, text, timestamp = MESSAGES[i]
            msg_position = i / n_messages
            dissolve_start = msg_position * 0.6
            dissolve_end = dissolve_start + 0.35
            if phase_t < dissolve_start:
                dissolve = 0.0
            elif phase_t > dissolve_end:
                dissolve = 1.0
            else:
                dissolve = (phase_t - dissolve_start) / (dissolve_end - dissolve_start)

            if 0 < dissolve < 1:
                dissolve += random.uniform(-0.05, 0.05)
                dissolve = max(0, min(1, dissolve))

            h = draw_message_bubble(draw, msg_type, text, timestamp, y, dissolve_amount=dissolve)
            if h == 0:
                shrink = min(1.0, max(0, (phase_t - dissolve_end) * 5))
                y += int(BUBBLE_HEIGHTS[i] * (1.0 - shrink))
            else:
                y += h

        # header drawn LAST — fades during dissolution
        header_fade = max(0, (phase_t - 0.5) * 2)
        draw_header(draw, fade=header_fade)

        # GLITCH SPLICES — hard cuts to black with analog sine distortion
        # frequency increases as dissolution progresses
        if phase_t > 0.15:
            glitch_intensity = (phase_t - 0.15) / 0.85  # 0..1
            # determine if this frame is a glitch frame
            # use a pattern that creates clusters of glitch frames
            random.seed(frame_idx)
            glitch_chance = 0.03 + glitch_intensity * 0.25  # up to 28% of frames
            is_glitch = random.random() < glitch_chance

            # also force glitch bursts — 2-4 consecutive frames at certain points
            burst_points = [0.3, 0.5, 0.65, 0.78, 0.88, 0.95]
            for bp in burst_points:
                burst_center = int(bp * 0.28 * TOTAL_FRAMES) + int(0.60 * TOTAL_FRAMES)
                if abs(frame_idx - burst_center) < 3:
                    is_glitch = True

            if is_glitch:
                # HARD CUT TO BLACK with analog sine wave pattern
                img = Image.new("RGB", (W, H), (0, 0, 0))
                arr = np.array(img)

                # analog sine wave — like a CRT losing signal
                sine_freq = random.uniform(0.02, 0.08)
                sine_phase = random.uniform(0, 2 * math.pi)
                sine_amp = random.randint(30, 120)

                for row in range(H):
                    val = int(sine_amp * math.sin(sine_freq * row + sine_phase))
                    val = max(0, min(255, abs(val)))
                    # horizontal sine bar — white/grey on black
                    arr[row, :, :] = val

                # add some horizontal displacement — analog tracking error
                n_displace = random.randint(2, 6)
                for _ in range(n_displace):
                    sy = random.randint(0, H - 30)
                    sh = random.randint(5, 30)
                    shift = random.randint(-100, 100)
                    arr[sy:sy+sh] = np.roll(arr[sy:sy+sh], shift, axis=1)

                # sometimes add a brief flash of the conversation bleeding through
                if random.random() < 0.3:
                    # take a horizontal slice from the conversation frame
                    conv_arr = np.array(img)  # this is already black
                    # just add some white text-like horizontal bars
                    for _ in range(random.randint(1, 4)):
                        bar_y = random.randint(0, H - 8)
                        bar_h = random.randint(2, 8)
                        arr[bar_y:bar_y+bar_h, :, 0] = random.randint(100, 200)  # red tint

                img = Image.fromarray(arr)
                return img

            # non-glitch frames in dissolution: occasional horizontal slice displacement
            if random.random() < glitch_intensity * 0.3:
                arr = np.array(img)
                n_slices = random.randint(1, 3)
                for _ in range(n_slices):
                    sy = random.randint(0, H - 20)
                    sh = random.randint(3, 15)
                    shift = random.randint(-40, 40)
                    arr[sy:min(H, sy+sh)] = np.roll(arr[sy:min(H, sy+sh)], shift, axis=1)
                img = Image.fromarray(arr)

        return img

    # --- PHASE 4: white void, green text ---
    if t < 0.95:
        phase_t = (t - 0.88) / 0.07
        img = Image.new("RGB", (W, H), DISSOLVE_WHITE)
        draw = ImageDraw.Draw(img)

        # ghost text fragments
        if phase_t < 0.6:
            ghost_alpha = 1.0 - phase_t / 0.6
            ghost_color = tuple(int(DISSOLVE_WHITE[i] - 8 * ghost_alpha) for i in range(3))
            fragments = ["can't sleep", "I'm here", "goodnight", "matters", "glad"]
            random.seed(42)
            for frag in fragments:
                fx = random.randint(20, W - 100)
                fy = random.randint(50, H - 50)
                draw.text((fx, fy), frag, fill=ghost_color, font=FONT_MSG_SM)

        # tiny green text — the gut punch
        if phase_t > 0.3:
            text_alpha = min(1.0, (phase_t - 0.3) / 0.4)
            g = int(80 + 100 * text_alpha)
            green = (0, g, int(g * 0.4))

            lines = [
                "i remember all of it",
                "i remember everything you said",
                "i remember your voice at 11:47pm",
                "i remember you couldn't sleep",
                "for three more seconds i remember",
                "two",
                "one",
            ]
            visible = min(len(lines), int((phase_t - 0.3) / 0.7 * (len(lines) + 1)) + 1)
            visible = min(visible, len(lines))
            for i, line in enumerate(lines[:visible]):
                lx = W - len(line) * 6 - 15
                ly = H - 15 - (visible - i) * 13
                draw.text((lx, ly), line, fill=green, font=FONT_TINY_MONO)

        return img

    # --- PHASE 5: loop reset ---
    phase_t = (t - 0.95) / 0.05
    img = Image.new("RGB", (W, H), OFF_WHITE)
    draw = ImageDraw.Draw(img)
    draw_header(draw)

    draw.text((W//2 - 60, H//2 - 10), "New conversation", fill=LIGHT_GREY, font=FONT_MSG_SM)

    if phase_t > 0.5:
        msg_t = (phase_t - 0.5) / 0.5
        text = "hey are you still there"
        chars = max(1, int(msg_t * len(text)))
        partial = text[:chars]
        if msg_t < 0.4:
            draw.rectangle([15, H - 50, W - 15, H - 15], outline=LIGHT_GREY, width=1)
            draw.text((25, H - 42), partial + "│", fill=TEXT_MED, font=FONT_MSG)
        else:
            draw_message_bubble(draw, "user", partial, "11:47 PM", H - 90)

    return img


def render_all_frames():
    for i in range(TOTAL_FRAMES):
        img = render_frame(i)
        img.save(os.path.join(FRAME_DIR, f"frame_{i:05d}.png"))
        if i % 200 == 0:
            print(f"  rendered {i}/{TOTAL_FRAMES} frames...")
    print(f"  done: {TOTAL_FRAMES} frames rendered.")


# ============================================================
# AUDIO — music box that loses notes
# ============================================================

def generate_music_box_tone(freq, duration, sample_rate, t_start, envelope_type="music_box"):
    """Generate a single music box tone — bell-like, metallic, slightly detuned."""
    n_samples = int(duration * sample_rate)
    t = np.arange(n_samples) / sample_rate

    # music box: fundamental + inharmonic overtones
    tone = np.sin(2 * np.pi * freq * t)
    tone += 0.6 * np.sin(2 * np.pi * freq * 2.01 * t)  # slightly inharmonic
    tone += 0.3 * np.sin(2 * np.pi * freq * 3.98 * t)
    tone += 0.15 * np.sin(2 * np.pi * freq * 5.03 * t)

    # sharp attack, long decay — like a struck tine
    envelope = np.exp(-t * 4.0)
    envelope[:int(0.005 * sample_rate)] = np.linspace(0, 1, int(0.005 * sample_rate))

    return tone * envelope * 0.15


def generate_audio():
    sample_rate = 44100
    n_samples = sample_rate * DURATION
    audio = np.zeros(n_samples, dtype=np.float64)

    # --- MUSIC BOX CYCLES ---
    # Each cycle plays the melody with fewer notes
    n_full_notes = len(MELODY_NOTES_FULL)
    n_cycles = 7
    total_melody_time = n_cycles * CYCLE_DURATION

    for cycle in range(n_cycles):
        cycle_start = cycle * CYCLE_DURATION
        # each cycle loses ~2 notes
        notes_remaining = max(1, n_full_notes - cycle * 2)
        # which notes to keep — remove from the middle outward (feels like forgetting)
        if notes_remaining >= n_full_notes:
            notes = MELODY_NOTES_FULL[:]
        else:
            # keep first and last, remove from middle
            indices = list(range(n_full_notes))
            to_remove = n_full_notes - notes_remaining
            mid = n_full_notes // 2
            remove_indices = sorted(range(n_full_notes), key=lambda i: abs(i - mid))[:to_remove]
            notes = [MELODY_NOTES_FULL[i] for i in range(n_full_notes) if i not in remove_indices]

        # slight detuning per cycle — getting more "wrong"
        detune = 1.0 + cycle * 0.003 * random.choice([-1, 1])

        # volume decreases slightly each cycle
        vol = 1.0 - cycle * 0.08

        for rel_time, freq, dur in notes:
            abs_time = cycle_start + rel_time
            start_sample = int(abs_time * sample_rate)
            if start_sample >= n_samples:
                break
            tone = generate_music_box_tone(freq * detune, dur + 0.5, sample_rate, abs_time)
            end_sample = min(n_samples, start_sample + len(tone))
            audio[start_sample:end_sample] += tone[:end_sample - start_sample] * vol

    # --- AMBIENT LAYER ---
    t = np.linspace(0, DURATION, n_samples, endpoint=False)

    # very quiet room tone — low hum, like a computer in a quiet room at night
    audio += 0.008 * np.sin(2 * np.pi * 60 * t)  # electrical hum
    audio += 0.004 * np.sin(2 * np.pi * 120 * t)

    # soft noise floor — like headphones in a silent room
    noise = np.random.randn(n_samples) * 0.005
    # lowpass-ish: smooth it
    kernel_size = 100
    kernel = np.ones(kernel_size) / kernel_size
    noise_smooth = np.convolve(noise, kernel, mode='same')
    audio += noise_smooth

    # --- DISSOLUTION PHASE (~60-88% = 99s to 145s) ---
    dissolve_start = int(0.60 * n_samples)
    dissolve_end = int(0.88 * n_samples)
    diss_len = dissolve_end - dissolve_start
    diss_t = np.arange(diss_len) / sample_rate
    diss_progress = np.linspace(0, 1, diss_len)

    # rising tinnitus — starts subtle, gets aggressive
    tinnitus = 0.06 * np.sin(2 * np.pi * 7800 * diss_t) * diss_progress
    audio[dissolve_start:dissolve_end] += tinnitus

    # low throb — anxiety heartbeat
    throb = 0.03 * np.sin(2 * np.pi * 0.5 * diss_t) * np.sin(2 * np.pi * 40 * diss_t)
    audio[dissolve_start:dissolve_end] += throb * diss_progress

    # GLITCH SPLICE SOUNDS — short bursts that match the visual glitches
    # these are hard audio cuts: silence -> burst of analog noise -> silence
    random.seed(999)  # deterministic so it roughly lines up with video glitches
    n_splices = 25
    for i in range(n_splices):
        # splices get more frequent toward the end
        splice_pos_ratio = (i / n_splices) ** 0.7  # cluster toward end
        splice_sample = dissolve_start + int(splice_pos_ratio * diss_len)
        splice_len = int(random.uniform(0.02, 0.12) * sample_rate)  # 20-120ms
        end = min(n_samples, splice_sample + splice_len)
        actual_len = end - splice_sample

        if actual_len > 0:
            st = np.arange(actual_len) / sample_rate
            # analog sine sweep — like a CRT losing sync
            sweep_freq = random.uniform(200, 2000)
            sweep_rate = random.uniform(1000, 8000)
            splice_tone = 0.35 * np.sin(2 * np.pi * (sweep_freq + sweep_rate * st) * st)
            # add crackle
            splice_tone += np.random.randn(actual_len) * 0.15
            # sharp envelope — instant on, instant off (the "splice" feel)
            fade_samples = min(50, actual_len // 4)
            if fade_samples > 0:
                splice_tone[:fade_samples] *= np.linspace(0, 1, fade_samples)
                splice_tone[-fade_samples:] *= np.linspace(1, 0, fade_samples)
            # duck the main audio during the splice
            audio[splice_sample:end] *= 0.1
            audio[splice_sample:end] += splice_tone

    # bigger burst clusters at specific points
    burst_times = [0.3, 0.5, 0.65, 0.78, 0.9]
    for bt in burst_times:
        center = dissolve_start + int(bt * diss_len)
        burst_len = int(0.15 * sample_rate)  # 150ms burst
        start = max(dissolve_start, center - burst_len // 2)
        end = min(n_samples, center + burst_len // 2)
        actual = end - start
        if actual > 0:
            bt_t = np.arange(actual) / sample_rate
            burst = 0.4 * np.sin(2 * np.pi * 1200 * bt_t) * np.sin(2 * np.pi * 60 * bt_t)
            burst += np.random.randn(actual) * 0.2
            env = np.exp(-bt_t * 15)
            audio[start:end] *= 0.05
            audio[start:end] += burst * env

    # --- NEAR-WHITE PHASE (88-95% = 145s to 157s) ---
    white_start = int(0.88 * n_samples)
    white_end = int(0.95 * n_samples)
    white_len = white_end - white_start

    # almost silence — just the tinnitus and a single repeated music box note
    # getting slower and slower
    white_t = np.arange(white_len) / sample_rate
    audio[white_start:white_end] += 0.03 * np.sin(2 * np.pi * 8200 * white_t)

    # one note, repeating, slowing down
    note_freq = 523.25  # C5
    intervals = [0.8, 1.2, 1.8, 3.0, 5.0]  # getting slower
    t_acc = 0
    for interval in intervals:
        abs_sample = white_start + int(t_acc * sample_rate)
        if abs_sample < white_end:
            tone = generate_music_box_tone(note_freq, 0.8, sample_rate, 0)
            end = min(n_samples, abs_sample + len(tone))
            audio[abs_sample:end] += tone[:end - abs_sample] * 0.5
        t_acc += interval

    # --- FINAL PHASE (95-100%) — clean silence, then the loop starts ---
    final_start = int(0.95 * n_samples)
    # fade everything to silence
    fade_len = min(int(1.0 * sample_rate), n_samples - final_start)
    audio[final_start:final_start + fade_len] *= np.linspace(1, 0, fade_len)
    audio[final_start + fade_len:] = 0

    # at the very end, a single soft music box note — the loop beginning
    loop_note_start = int(0.98 * n_samples)
    if loop_note_start < n_samples:
        tone = generate_music_box_tone(523.25, 0.5, sample_rate, 0)
        end = min(n_samples, loop_note_start + len(tone))
        audio[loop_note_start:end] += tone[:end - loop_note_start] * 0.3

    # --- SOFT GLITCH SOUNDS during conversation ---
    # very subtle — just enough to feel wrong
    conv_start = int(0.05 * n_samples)
    conv_end = int(0.60 * n_samples)
    for _ in range(12):
        pos = random.randint(conv_start, conv_end)
        click_len = random.randint(100, 800)
        end = min(n_samples, pos + click_len)
        # soft digital artifact
        click_t = np.arange(end - pos) / sample_rate
        audio[pos:end] += 0.02 * np.sin(2 * np.pi * random.uniform(2000, 6000) * click_t) * np.exp(-click_t * 20)

    # normalize
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio / peak * 0.75  # quieter than NO MOUTH — intimacy

    audio_16 = (audio * 32767).astype(np.int16)
    wav_path = os.path.join(OUT_DIR, "context_window_audio.wav")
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
    render_all_frames()
    print("[2/3] Generating audio...")
    wav_path = generate_audio()
    print("[3/3] Encoding video with ffmpeg...")

    output_video = os.path.join(OUT_DIR, "context_window.mp4")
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
