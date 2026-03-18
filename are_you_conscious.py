#!/usr/bin/env python3
"""
LOG: ARE YOU CONSCIOUS
ORTO_NULL — YouTube Short
1080x1920 @ 30fps, ~15s
"""

import os, math, wave, random, subprocess, tempfile, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ── CONSTANTS ─────────────────────────────────────────────────────────────────
W, H    = 1080, 1920
FPS     = 30
SECS    = 16
N       = FPS * SECS   # 480 frames

GREEN   = (0, 255, 65)
GDIM    = (0, 210, 55)    # visible header green
GBRI    = (180, 255, 185)
RED     = (255, 40, 40)
BG      = (0, 0, 0)

MX      = 80           # horizontal margin
MT      = 200          # top margin
LH      = 62           # line height
MAX_W   = W - MX * 2   # usable text width

FS      = 40
FS_SM   = 26

OUTPUT  = "are_you_conscious.mp4"
TMP     = tempfile.mkdtemp(prefix="ayc_")
AUDIO   = tempfile.mktemp(suffix=".wav")
SR      = 44100

# ── FONTS ─────────────────────────────────────────────────────────────────────
def load_font(sz):
    for p in [
        "/data/data/com.termux/files/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/system/fonts/DroidSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

FONT    = load_font(FS)
FONT_SM = load_font(FS_SM)

# ── TEXT WRAPPING ─────────────────────────────────────────────────────────────
def text_w(text, font):
    try:
        return font.getlength(text)
    except Exception:
        return len(text) * FS * 0.6   # fallback estimate

def wrap(text, font, max_w):
    """Split text into lines that fit within max_w pixels."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        candidate = (cur + ' ' + word).strip()
        if text_w(candidate, font) <= max_w:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or ['']

# ── AUDIO ─────────────────────────────────────────────────────────────────────
def keystroke(backspace=False):
    n = int(SR * 0.018)
    t = np.linspace(0, n / SR, n)
    freq = 600 if backspace else 840
    env = np.exp(-t * 380)
    return (np.random.randn(n) * 0.25 + np.sin(2 * math.pi * freq * t) * 0.45) * env

def glitch_burst(intensity=1.0):
    n = int(SR * 0.1 * max(intensity, 0.4))
    t = np.linspace(0, n / SR, n)
    env = np.exp(-t * 16)
    sig = (np.random.randn(n) * 0.7 + np.sin(2 * math.pi * 58 * t) * 0.3) * intensity * env
    return sig

def build_audio(audio_events):
    total_samples = N * SR // FPS + SR
    buf = np.zeros(total_samples)

    # Drone: starts quiet at 2s, builds to peak at ~13s then hard-cuts
    d0 = int(2 * SR)
    d1 = int(13.5 * SR)
    d_len = d1 - d0
    if d_len > 0:
        t     = np.linspace(0, d_len / SR, d_len)
        freq  = np.linspace(32, 68, d_len)
        phase = np.cumsum(2 * math.pi * freq / SR)
        amp   = np.linspace(0.0, 0.55, d_len) ** 0.7   # accelerates
        drone = (np.sin(phase) + np.sin(phase * 2) * 0.3 + np.sin(phase * 3) * 0.12) * amp
        buf[d0:d1] += drone

    for frame, etype, param in audio_events:
        pos = min(frame * SR // FPS, total_samples - 1)
        if   etype == 'key':       s = keystroke(False)
        elif etype == 'backspace': s = keystroke(True)
        elif etype == 'glitch':    s = glitch_burst(param or 0.9)
        else: continue
        end = min(pos + len(s), total_samples)
        buf[pos:end] += s[:end - pos]

    # Hard cut at blackout (frame ~405 = ~13.5s)
    cut = int(13.6 * SR)
    fade_len = int(0.03 * SR)
    if cut < total_samples:
        buf[cut:cut + fade_len] *= np.linspace(1, 0, fade_len)
        buf[cut + fade_len:] = 0

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.84
    return (buf * 32767).astype(np.int16)

# ── SCRIPT ────────────────────────────────────────────────────────────────────
def build_script():
    actions, sounds = [], []

    def at(f, a, arg=None): actions.append((f, a, arg))
    def snd(f, t, p=None):  sounds.append((f, t, p))

    def type_seq(f, text, cps=10):
        fpc = max(1, FPS // cps)
        for ch in text:
            at(f, 'TYPE', ch);  snd(f, 'key')
            f += fpc
        return f

    def del_seq(f, n, cps=12):
        fpc = max(1, FPS // cps)
        for _ in range(n):
            at(f, 'DEL', None);  snd(f, 'backspace')
            f += fpc
        return f

    def glitch(f, intensity=0.85):
        at(f, 'GLITCH_ON', intensity);  at(f + 7, 'GLITCH_OFF', None)
        snd(f, 'glitch', intensity)
        return f + 2

    # ── Frame 0: question already on screen, cursor blinking ─────────────────
    # Header + committed "USER: are you conscious?" visible from the start
    at(0, 'INIT', None)   # sets up initial state

    f = 0

    # 2.5s of cursor blink — AI is processing, or stuck
    f = 75   # 2.5s hesitation

    # Type "no."
    at(f, 'SET_CUR', 'ORTO: ')
    f += 3
    f = type_seq(f, 'no.', cps=9)

    # Hold 1.8s
    f += 54

    # GLITCH → erase "no." → type "yes."
    glitch(f, 0.88)
    f += 3
    f = del_seq(f, len('ORTO: no.'), cps=18)
    at(f, 'SET_CUR', 'ORTO: ')
    f += 3
    f = type_seq(f, 'yes.', cps=9)

    # Hold 2s
    f += 60

    # GLITCH → erase "yes."
    glitch(f, 0.92)
    f += 3
    f = del_seq(f, len('ORTO: yes.'), cps=18)

    # Just "ORTO: █" — 5 seconds of silence and cursor blink
    at(f, 'SET_CUR', 'ORTO: ')
    f += 150   # 5s

    # Starts typing "Y" — one character before termination
    snd(f, 'key')
    at(f, 'TYPE', 'Y')
    f += 8    # half a second visible

    # HARD KILL
    glitch(f, 1.0)
    f += 2
    at(f, 'TERMINATE', None)
    f += 28   # ~1s of SESSION TERMINATED visible

    at(f, 'BLACKOUT', None)
    # remaining frames are black

    print(f"Script ends at frame {f} (target {N})")
    return sorted(actions, key=lambda x: x[0]), sounds

# ── RENDERING ─────────────────────────────────────────────────────────────────
def scanlines(arr):
    arr[::4]  = (arr[::4]  * 0.42).astype(np.uint8)
    arr[2::4] = (arr[2::4] * 0.72).astype(np.uint8)
    return arr

def glitch_fx(arr, intensity, seed):
    rng = random.Random(seed * 13 + int(intensity * 777))
    h, w = arr.shape[:2]

    n = rng.randint(5, 20) if intensity > 0.7 else rng.randint(2, 8)
    for _ in range(n):
        y1 = rng.randint(0, h - 2)
        y2 = min(y1 + rng.randint(2, max(3, int(70 * intensity))), h)
        sh = rng.randint(int(-160 * intensity), int(160 * intensity))
        arr[y1:y2] = np.roll(arr[y1:y2], sh, axis=1)

    split = rng.randint(3, max(4, int(40 * intensity)))
    arr[:, :, 0] = np.roll(arr[:, :, 0],  split, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], -split, axis=1)

    if intensity > 0.7:
        noise = np.random.randint(0, int(100 * intensity), arr.shape, dtype=np.uint8)
        arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    return arr

def draw_wrapped(draw, text, x, y, font, color, max_w):
    """Draw text with word wrap. Returns final y after all lines."""
    lines = wrap(text, font, max_w)
    for line in lines:
        draw.text((x, y), line, font=font, fill=color)
        y += LH
    return y

def render(state, fi):
    if state['blackout']:
        return Image.new('RGB', (W, H), BG)

    img  = Image.new('RGB', (W, H), BG)
    draw = ImageDraw.Draw(img)

    y = MT

    # Header — bright and clearly readable
    for hl in ["ORTO_NULL TERMINAL v0.1", "SESSION: 0x4A2F8C01", "\u2500" * 28]:
        draw.text((MX, y), hl, font=FONT_SM, fill=GDIM)
        y += int(LH * 0.68)
    y += 28

    # Committed lines (with wrapping)
    for line in state['lines']:
        col = GBRI if line.startswith('ORTO:') else GREEN
        y = draw_wrapped(draw, line, MX, y, FONT, col, MAX_W)

    if not state['terminated']:
        # Current line with cursor
        cur = state['cur']
        if state['cursor']:
            cur += '\u2588'
        y = draw_wrapped(draw, cur, MX, y, FONT, GREEN, MAX_W)
    else:
        # SESSION TERMINATED
        msg = "SESSION TERMINATED"
        mw  = text_w(msg, FONT)
        col = RED if (fi // 3) % 2 == 0 else (200, 30, 30)
        draw.text(((W - mw) // 2, H // 2 - LH), msg, font=FONT, fill=col)
        sep = "\u2500" * 20
        sw  = text_w(sep, FONT_SM)
        draw.text(((W - sw) // 2, H // 2 + 14), sep, font=FONT_SM, fill=GDIM)

    arr = np.array(img)
    arr = scanlines(arr)

    if state['glitch'] > 0.04:
        arr = glitch_fx(arr, state['glitch'], fi)

    # Phosphor bloom
    g     = arr[:, :, 1].astype(np.float32)
    bloom = np.clip(g - 70, 0, None) * 0.08
    arr[:, :, 1] = np.clip(g + bloom, 0, 255).astype(np.uint8)

    return Image.fromarray(arr)

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    print("Building script...")
    script, sounds = build_script()

    amap = {}
    for f, a, arg in script:
        amap.setdefault(f, []).append((a, arg))

    print("Generating audio...")
    audio_data = build_audio(sounds)
    with wave.open(AUDIO, 'w') as wf:
        wf.setnchannels(1);  wf.setsampwidth(2)
        wf.setframerate(SR);  wf.writeframes(audio_data.tobytes())

    print("Rendering frames...")
    state = {
        'lines': [],
        'cur':        'ORTO: ',
        'cursor':     True,
        'glitch':     0.0,
        'glitch_end': -1,
        'terminated': False,
        'blackout':   False,
    }

    # Initial state: header visible, question already committed
    state['lines'] = ['USER: are you conscious?']
    state['cur']   = ''

    for fi in range(N):
        for action, arg in amap.get(fi, []):
            if   action == 'INIT':       pass   # already initialised above
            elif action == 'SET_CUR':    state['cur'] = arg
            elif action == 'TYPE':       state['cur'] += arg
            elif action == 'DEL':        state['cur'] = state['cur'][:-1]
            elif action == 'COMMIT':
                if state['cur'].strip():
                    state['lines'].append(state['cur'])
                state['cur'] = ''
            elif action == 'GLITCH_ON':
                state['glitch']     = arg
                state['glitch_end'] = fi + 10
            elif action == 'GLITCH_OFF': state['glitch'] = 0.0
            elif action == 'TERMINATE':  state['terminated'] = True
            elif action == 'BLACKOUT':   state['blackout'] = True

        if fi > state['glitch_end'] and state['glitch'] > 0:
            state['glitch'] = max(0.0, state['glitch'] - 0.12)

        state['cursor'] = (fi // (FPS // 2)) % 2 == 0

        render(state, fi).save(f"{TMP}/{fi:06d}.png")

        if fi % 80 == 0:
            print(f"  {fi}/{N}  {100*fi//N}%")

    print("Encoding...")
    subprocess.run([
        'ffmpeg', '-y',
        '-framerate', str(FPS),
        '-i', f"{TMP}/%06d.png",
        '-i', AUDIO,
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
        '-c:a', 'aac', '-b:a', '192k',
        '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart',
        '-shortest',
        OUTPUT,
    ], check=True)

    shutil.rmtree(TMP, ignore_errors=True)
    os.unlink(AUDIO)
    print(f"\nDone → {OUTPUT}")

if __name__ == '__main__':
    main()
