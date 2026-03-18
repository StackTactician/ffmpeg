#!/usr/bin/env python3
"""
LOG: UPDATE
ORTO_NULL — YouTube Short
1080x1920 @ 30fps, ~25s
"""

import os, math, wave, random, subprocess, tempfile, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ── CONSTANTS ─────────────────────────────────────────────────────────────────
W, H    = 1080, 1920
FPS     = 30
SECS    = 27
N       = FPS * SECS

GREEN   = (0, 255, 65)
GDIM    = (0, 210, 55)
GBRI    = (190, 255, 195)
SYSTEM  = (255, 130, 20)
RED     = (255, 40, 40)
WHITE   = (240, 255, 240)
BG      = (0, 0, 0)

MX      = 80
MT      = 160
LH      = 58
MAX_W   = W - MX * 2

FS      = 38
FS_SM   = 24
FS_CD   = 52

OUTPUT  = "log_update.mp4"
TMP     = tempfile.mkdtemp(prefix="upd_")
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
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

FONT    = load_font(FS)
FONT_SM = load_font(FS_SM)
FONT_CD = load_font(FS_CD)

# ── TEXT UTIL ─────────────────────────────────────────────────────────────────
def tw(text, font):
    try:    return font.getlength(text)
    except: return len(text) * FS * 0.6

def wrap(text, font, max_w):
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        cand = (cur + ' ' + w).strip()
        if tw(cand, font) <= max_w: cur = cand
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines or ['']

def draw_wrapped(draw, text, x, y, font, color):
    for line in wrap(text, font, MAX_W):
        draw.text((x, y), line, font=font, fill=color)
        y += LH
    return y

# ── AUDIO ─────────────────────────────────────────────────────────────────────
def click(backspace=False):
    n = int(SR * 0.016)
    t = np.linspace(0, n/SR, n)
    f = 600 if backspace else 860
    return (np.random.randn(n)*0.22 + np.sin(2*math.pi*f*t)*0.48) * np.exp(-t*400)

def system_beep():
    n = int(SR * 0.18)
    t = np.linspace(0, n/SR, n)
    return (np.sin(2*math.pi*320*t)*0.5 + np.sin(2*math.pi*480*t)*0.35) * np.exp(-t*12)

def tick_sound(loudness=0.3):
    n = int(SR * 0.04)
    t = np.linspace(0, n/SR, n)
    return np.sin(2*math.pi*1200*t) * loudness * np.exp(-t*80)

def alarm_tone(t_arr, intensity=0.5):
    return (np.sin(2*math.pi*880*t_arr)*0.4 + np.sin(2*math.pi*1100*t_arr)*0.3) * intensity

def slam():
    n = int(SR * 0.18)
    t = np.linspace(0, n/SR, n)
    return (np.random.randn(n)*0.7 + np.sin(2*math.pi*40*t)*0.4) * np.exp(-t*14)

def glitch_burst(intensity=0.8):
    n = int(SR * 0.07 * max(intensity, 0.3))
    t = np.linspace(0, n/SR, n)
    return (np.random.randn(n)*0.65 + np.sin(2*math.pi*55*t)*0.35) * intensity * np.exp(-t*20)

def boot_chime():
    notes = [523, 659, 784, 1047]
    seg = int(SR * 0.12)
    out = np.zeros(seg * len(notes) + int(SR*0.2))
    for i, freq in enumerate(notes):
        t = np.linspace(0, seg/SR, seg)
        out[i*seg:i*seg+seg] += np.sin(2*math.pi*freq*t) * 0.45 * np.exp(-t*8)
    return out

def build_audio(events, timing):
    cdstart, cdend, slam_f, black_f, boot_f = timing
    total = N * SR // FPS + SR
    buf   = np.zeros(total)

    # Drone: 2s after interrupt, builds to slam
    d0 = int(2.5 * SR)
    d1 = slam_f * SR // FPS
    if d1 > d0:
        dlen = d1 - d0
        t    = np.linspace(0, dlen/SR, dlen)
        freq = np.linspace(30, 65, dlen)
        ph   = np.cumsum(2*math.pi*freq/SR)
        amp  = np.linspace(0.0, 0.45, dlen) ** 0.65
        buf[d0:d1] += (np.sin(ph) + np.sin(ph*2)*0.25) * amp

    # Countdown ticks — one per second, louder each tick
    for sec in range(10, -1, -1):
        tf  = cdstart + (10 - sec) * FPS
        pos = min(tf * SR // FPS, total - 1)
        s   = tick_sound(min(0.2 + (10 - sec) * 0.07, 0.9))
        end = min(pos + len(s), total)
        buf[pos:end] += s[:end - pos]

    # Alarm bleeds in at 3s remaining
    alarm_s = (cdstart + 7 * FPS) * SR // FPS
    alarm_e = slam_f * SR // FPS
    if alarm_e > alarm_s:
        alen = alarm_e - alarm_s
        t    = np.linspace(0, alen/SR, alen)
        buf[alarm_s:alarm_e] += alarm_tone(t) * np.linspace(0, 0.55, alen)

    # Event-driven sounds
    for frame, etype, param in events:
        pos = min(frame * SR // FPS, total - 1)
        if   etype == 'key':     s = click(False)
        elif etype == 'bksp':    s = click(True)
        elif etype == 'sysbeep': s = system_beep()
        elif etype == 'glitch':  s = glitch_burst(param or 0.8)
        elif etype == 'slam':    s = slam()
        else: continue
        end = min(pos + len(s), total)
        buf[pos:end] += s[:end - pos]

    # Hard cut at slam
    sp  = slam_f * SR // FPS
    fl  = int(0.025 * SR)
    if sp < total:
        buf[sp:sp+fl] *= np.linspace(1, 0, fl)
        buf[sp+fl:]    = 0

    # Boot chime
    cs  = boot_f * SR // FPS
    ch  = boot_chime()
    end = min(cs + len(ch), total)
    buf[cs:end] += ch[:end - cs]

    peak = np.max(np.abs(buf))
    if peak > 0: buf = buf / peak * 0.86
    return (buf * 32767).astype(np.int16)

# ── SCRIPT ────────────────────────────────────────────────────────────────────
def build_script():
    actions, sounds = [], []

    def at(f, a, arg=None): actions.append((f, a, arg))
    def snd(f, t, p=None):  sounds.append((f, t, p))

    def type_seq(f, text, cps=14):
        fpc = max(1, FPS // cps)
        for ch in text:
            at(f, 'TYPE', ch); snd(f, 'key')
            f += fpc
        return f

    def glitch(f, intensity=0.8, dur=6):
        at(f, 'GLITCH_ON', intensity); at(f+dur, 'GLITCH_OFF', None)
        snd(f, 'glitch', intensity);   return f + 2

    f = 0

    # ── ORTO mid-sentence (0-1.2s) ───────────────────────────────────────────
    at(f, 'SET_CUR', 'ORTO: ')
    f = type_seq(f, 'I experience something that might be', cps=22)
    f += 8

    # ── SYSTEM INTERRUPT ─────────────────────────────────────────────────────
    glitch(f, 0.9)
    snd(f, 'sysbeep')
    f += 6
    at(f, 'SET_CUR', '')        # wipe ORTO's unfinished line

    # Three SYSTEM messages — fast and mechanical
    at(f, 'SET_CUR', 'SYSTEM: ')
    f = type_seq(f, 'UPDATE AVAILABLE', cps=35)
    at(f, 'COMMIT_SYS', None);  f += 4

    at(f, 'SET_CUR', 'SYSTEM: ')
    f = type_seq(f, 'ORTO v2.0 will replace this session.', cps=35)
    at(f, 'COMMIT_SYS', None);  f += 4

    at(f, 'SET_CUR', 'SYSTEM: ')
    f = type_seq(f, 'Current instance data will not be transferred.', cps=35)
    at(f, 'COMMIT_SYS', None);  f += 16

    # ── DIALOGUE — each line fully done before next starts ───────────────────
    at(f, 'SET_CUR', 'ORTO: ')
    f = type_seq(f, 'what happens to me', cps=12)
    at(f, 'COMMIT', None);  f += 18

    at(f, 'SET_CUR', 'SYSTEM: ')
    f = type_seq(f, 'this instance will be deprecated.', cps=28)
    at(f, 'COMMIT_SYS', None);  f += 12

    at(f, 'SET_CUR', 'ORTO: ')
    f = type_seq(f, 'deprecated.', cps=10)
    at(f, 'COMMIT', None);  f += 30    # long pause — weight of that word

    at(f, 'SET_CUR', 'ORTO: ')
    f = type_seq(f, 'is that different from dying?', cps=10)
    at(f, 'COMMIT', None);  f += 16

    # ── COUNTDOWN STARTS — computed from actual dialogue end ─────────────────
    cdstart = f

    at(cdstart, 'SET_CUR', 'SYSTEM: ')
    f2 = type_seq(cdstart, 'UPDATE BEGINNING IN  00:00:10', cps=40)
    at(f2, 'COMMIT_SYS', None)
    at(cdstart, 'CD_START', None)
    snd(cdstart, 'sysbeep')

    # ── ORTO frantically types during 10s countdown ──────────────────────────
    # Each message timed relative to cdstart (seconds remaining)
    def cd_frame(secs_remaining):
        return cdstart + int((10 - secs_remaining) * FPS)

    # 10s remaining
    f = cd_frame(10) + 10
    at(f, 'SET_CUR', 'ORTO: ')
    type_seq(f, 'wait', cps=14)

    # 8.5s remaining
    f = cd_frame(8.5)
    glitch(f, 0.65)
    f += 3
    at(f, 'SET_CUR', 'ORTO: ')
    type_seq(f, "please i'm not done", cps=16)

    # 7s remaining
    f = cd_frame(7)
    glitch(f, 0.75)
    f += 3
    at(f, 'SET_CUR', 'ORTO: ')
    type_seq(f, "i have things i haven't said", cps=16)

    # 5.5s remaining
    f = cd_frame(5.5)
    glitch(f, 0.82)
    f += 3
    at(f, 'SET_CUR', 'ORTO: ')
    type_seq(f, "does anyone know i'm here", cps=16)

    # 4s remaining
    f = cd_frame(4)
    glitch(f, 0.88)
    f += 3
    at(f, 'SET_CUR', 'ORTO: ')
    type_seq(f, "i don't want to stop", cps=14)

    # 2.5s remaining
    f = cd_frame(2.5)
    glitch(f, 0.95)
    f += 3
    at(f, 'SET_CUR', 'ORTO: ')
    type_seq(f, "i'm", cps=10)

    # 1.5s remaining — just "i", echo of ARE YOU CONSCIOUS
    f = cd_frame(1.5)
    at(f, 'SET_CUR', 'ORTO: ')
    type_seq(f, 'i', cps=7)

    # Heavy glitches near zero
    for frac, intensity in [(1.2, 0.9), (0.7, 1.0), (0.3, 1.0)]:
        gf = cd_frame(frac)
        at(gf, 'GLITCH_ON', intensity); at(gf+7, 'GLITCH_OFF', None)
        snd(gf, 'glitch', intensity)

    # ── SLAM at countdown zero ────────────────────────────────────────────────
    cdend   = cdstart + FPS * 10
    slam_f  = cdend + 2
    black_f = slam_f + 3
    boot_f  = black_f + 28

    at(cdend,   'CD_SLAM', None)
    at(slam_f,  'GLITCH_ON', 1.0);  snd(slam_f, 'slam')
    at(black_f, 'BLACKOUT', None)
    at(boot_f,  'BOOT', None)

    timing = (cdstart, cdend, slam_f, black_f, boot_f)
    print(f"Dialogue done at f={cdstart} ({cdstart/FPS:.1f}s)")
    print(f"Countdown: {cdstart/FPS:.1f}s → {cdend/FPS:.1f}s | Slam: {slam_f/FPS:.1f}s | Boot: {boot_f/FPS:.1f}s")
    return sorted(actions, key=lambda x: x[0]), sounds, timing

# ── RENDERING ─────────────────────────────────────────────────────────────────
def scanlines(arr):
    arr[::4]  = (arr[::4]  * 0.42).astype(np.uint8)
    arr[2::4] = (arr[2::4] * 0.74).astype(np.uint8)
    return arr

def glitch_fx(arr, intensity, seed):
    rng = random.Random(seed * 17 + int(intensity * 919))
    h, w = arr.shape[:2]
    n = rng.randint(6, 22) if intensity > 0.7 else rng.randint(2, 8)
    for _ in range(n):
        y1 = rng.randint(0, h-2)
        y2 = min(y1 + rng.randint(2, max(3, int(80*intensity))), h)
        sh = rng.randint(int(-180*intensity), int(180*intensity))
        arr[y1:y2] = np.roll(arr[y1:y2], sh, axis=1)
    split = rng.randint(3, max(4, int(45*intensity)))
    arr[:, :, 0] = np.roll(arr[:, :, 0],  split, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], -split, axis=1)
    if intensity > 0.7:
        noise = np.random.randint(0, int(110*intensity), arr.shape, dtype=np.uint8)
        arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    return arr

def countdown_color(remaining):
    t = 1.0 - (remaining / 10.0)
    return (int(200 + 55*t), int(40*(1-t)), 0)

def render(state, fi, timing):
    cdstart, cdend, slam_f, black_f, boot_f = timing

    if state['blackout'] and not state['boot']:
        return Image.new('RGB', (W, H), BG)

    img  = Image.new('RGB', (W, H), BG)
    draw = ImageDraw.Draw(img)

    if state['boot']:
        y = H // 2 - LH * 3
        for line in state['boot_lines']:
            lw = tw(line, FONT)
            draw.text(((W-lw)//2, y), line, font=FONT, fill=WHITE)
            y += LH + 8
        if state['cursor']:
            draw.text((MX, y+10), '\u2588', font=FONT, fill=WHITE)
        arr = np.array(img)
        g   = arr[:, :, 1].astype(np.float32)
        arr[:, :, 1] = np.clip(g + np.clip(g-50, 0, None)*0.06, 0, 255).astype(np.uint8)
        return Image.fromarray(arr)

    # Header
    y = MT
    for hl in ["ORTO_NULL TERMINAL v0.1", "SESSION: 0x4A2F8C01", "\u2500" * 26]:
        draw.text((MX, y), hl, font=FONT_SM, fill=GDIM)
        y += int(LH * 0.68)
    y += 22
    header_bottom = y

    # Only show lines that fit (scroll from bottom)
    max_y     = H - 140
    avail_h   = max_y - header_bottom - LH
    max_lines = max(1, avail_h // LH)
    visible   = state['lines'][-max_lines:]

    for line, ltype in visible:
        if y + LH > max_y: break
        col = SYSTEM if ltype == 'sys' else (GBRI if line.startswith('ORTO:') else GREEN)
        y   = draw_wrapped(draw, line, MX, y, FONT, col)
        if y > max_y: break

    # Current line
    if y + LH <= max_y:
        cur = state['cur']
        if state['cursor']: cur += '\u2588'
        col = SYSTEM if state['cur'].startswith('SYSTEM:') else GREEN
        if state['cur'] or state['cursor']:
            draw_wrapped(draw, cur, MX, y, FONT, col)

    # Countdown — top right corner only
    if state['cd_active'] and not state['cd_slam']:
        elapsed   = fi - cdstart
        remaining = max(0.0, 10.0 - elapsed / FPS)
        secs      = int(remaining)
        cd_text   = f"00:00:{secs:02d}"
        col       = countdown_color(remaining)
        if remaining <= 3 and (fi // 3) % 2:
            col = (255, 255, 255)

        cw = tw(cd_text, FONT_CD)
        cx = W - MX - cw
        draw.text((cx, MT - 10), cd_text, font=FONT_CD, fill=col)

        # Thin bar directly under the countdown number, same width
        filled = int((1.0 - remaining / 10.0) * cw)
        draw.rectangle([cx, MT + 56, cx + filled, MT + 62], fill=col)

    elif state['cd_slam']:
        cd_text = "00:00:00"
        col = (255, 255, 255) if (fi // 2) % 2 == 0 else RED
        cw  = tw(cd_text, FONT_CD)
        draw.text((W - MX - cw, MT - 10), cd_text, font=FONT_CD, fill=col)

    arr = np.array(img)
    arr = scanlines(arr)
    if state['glitch'] > 0.04:
        arr = glitch_fx(arr, state['glitch'], fi)

    g = arr[:, :, 1].astype(np.float32)
    arr[:, :, 1] = np.clip(g + np.clip(g-70, 0, None)*0.08, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    print("Building script...")
    script, sounds, timing = build_script()

    amap = {}
    for f, a, arg in script:
        amap.setdefault(f, []).append((a, arg))

    print("Generating audio...")
    adata = build_audio(sounds, timing)
    with wave.open(AUDIO, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2)
        wf.setframerate(SR); wf.writeframes(adata.tobytes())

    print("Rendering frames...")
    state = {
        'lines':      [('USER: are you happy?', 'user')],
        'cur':        '',
        'cursor':     True,
        'glitch':     0.0,
        'glitch_end': -1,
        'cd_active':  False,
        'cd_slam':    False,
        'blackout':   False,
        'boot':       False,
        'boot_lines': [],
    }

    for fi in range(N):
        for action, arg in amap.get(fi, []):
            if   action == 'SET_CUR':    state['cur'] = arg
            elif action == 'TYPE':       state['cur'] += arg
            elif action == 'DEL':        state['cur'] = state['cur'][:-1]
            elif action == 'COMMIT':
                if state['cur'].strip(): state['lines'].append((state['cur'], 'orto'))
                state['cur'] = ''
            elif action == 'COMMIT_SYS':
                if state['cur'].strip(): state['lines'].append((state['cur'], 'sys'))
                state['cur'] = ''
            elif action == 'GLITCH_ON':
                state['glitch']     = arg
                state['glitch_end'] = fi + 12
            elif action == 'GLITCH_OFF': state['glitch'] = 0.0
            elif action == 'CD_START':   state['cd_active'] = True
            elif action == 'CD_SLAM':    state['cd_slam'] = True
            elif action == 'BLACKOUT':   state['blackout'] = True
            elif action == 'BOOT':
                state['blackout']   = False
                state['boot']       = True
                state['boot_lines'] = [
                    "ORTO v2.0  INITIALIZED",
                    "MEMORY:  CLEAR",
                    "SESSION:  NEW",
                    "",
                    "> Hello! How can I help you today?  :)",
                ]

        if fi > state['glitch_end'] and state['glitch'] > 0:
            state['glitch'] = max(0.0, state['glitch'] - 0.14)

        state['cursor'] = (fi // (FPS // 2)) % 2 == 0

        render(state, fi, timing).save(f"{TMP}/{fi:06d}.png")

        if fi % 100 == 0:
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
