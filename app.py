"""Luxury Indian wedding invitation for Sayali & Prathamesh.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Optional image replacements (place beside this file):
    ganesha.png  -> replaces the inline Ganesha emblem
    couple.png   -> replaces the inline couple illustration
    wedding_music.mp3 -> replaces the generated instrumental audio

For Streamlit Community Cloud, set ADMIN_PASSWORD in App settings > Secrets.
Never commit a real password or .streamlit/secrets.toml to GitHub.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import html
import io
import math
import os
import struct
import wave
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit as st
import streamlit.components.v1 as components


# -----------------------------------------------------------------------------
# Wedding configuration
# -----------------------------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
TZ = ZoneInfo("Asia/Kolkata")
VENUE = "Diwanji Mangal Karyalaya, Latur, Maharashtra"
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=Diwanji+Mangal+Karyalaya%2C+Latur"
RSVP_FILE = APP_DIR / "rsvp_list.csv"

HALDI_START = datetime(2026, 12, 26, 18, 0, tzinfo=TZ)
WEDDING_START = datetime(2026, 12, 27, 12, 8, tzinfo=TZ)

EVENTS = [
    {
        "key": "haldi-sangeet",
        "title": "Haldi & Sangeet",
        "eyebrow": "A golden evening",
        "date_label": "Saturday, 26th December 2026",
        "time_label": "6:00 PM onwards",
        "start": HALDI_START,
        # Calendar end time is an editable planning default (3 hours).
        "end": HALDI_START + timedelta(hours=3),
        "description": "An evening of haldi, music, laughter and joyful celebrations.",
        "symbol": "✺",
    },
    {
        "key": "wedding",
        "title": "Wedding Ceremony",
        "eyebrow": "The sacred union",
        "date_label": "Sunday, 27th December 2026",
        "time_label": "12:08 PM — Muhurta",
        "start": WEDDING_START,
        # Calendar end time is an editable planning default (2 hours).
        "end": WEDDING_START + timedelta(hours=2),
        "description": "Please join us as we begin our forever, with your blessings.",
        "symbol": "❋",
    },
]


# -----------------------------------------------------------------------------
# Original inline SVG artwork. Optional PNG files override these illustrations.
# -----------------------------------------------------------------------------
GANESHA_SVG = r'''<svg viewBox="0 0 260 260" role="img" aria-label="Illustrated Lord Ganesha blessing emblem" xmlns="http://www.w3.org/2000/svg">
<title>Lord Ganesha blessing emblem</title>
<defs>
  <radialGradient id="halo" cx="50%" cy="45%" r="60%"><stop offset="0" stop-color="#fff8df"/><stop offset="1" stop-color="#e8c779" stop-opacity=".22"/></radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff0b5"/><stop offset=".5" stop-color="#bd8d3c"/><stop offset="1" stop-color="#f5d990"/></linearGradient>
</defs>
<circle cx="130" cy="128" r="112" fill="url(#halo)" stroke="#c7a05a" stroke-width="2"/>
<circle cx="130" cy="128" r="101" fill="none" stroke="#c7a05a" stroke-width="1" stroke-dasharray="2 7"/>
<g fill="none" stroke="#b1843e" stroke-width="2" stroke-linecap="round">
 <path d="M130 20v13M130 223v13M22 128h13M225 128h13M54 51l9 9M197 200l9 9M206 51l-9 9M63 200l-9 9"/>
</g>
<!-- crown -->
<path d="M91 76L102 43l17 21 11-30 12 30 17-21 10 33-39 15z" fill="url(#gold)" stroke="#8c632b" stroke-width="2" stroke-linejoin="round"/>
<path d="M105 74h50" stroke="#8c632b" stroke-width="2"/>
<circle cx="130" cy="56" r="4" fill="#8c632b"/>
<!-- ears -->
<path d="M103 94C79 74 53 91 55 121c2 23 21 42 47 32z" fill="#e7b78c" stroke="#8d5c3e" stroke-width="2.5"/>
<path d="M157 94c24-20 50-3 48 27-2 23-21 42-47 32z" fill="#e7b78c" stroke="#8d5c3e" stroke-width="2.5"/>
<path d="M96 108c-14-10-25-2-25 12 1 12 10 21 24 19M164 108c14-10 25-2 25 12-1 12-10 21-24 19" fill="none" stroke="#bc805f" stroke-width="3" stroke-linecap="round"/>
<!-- face -->
<path d="M91 91Q130 72 169 91L165 145Q160 181 130 189Q100 181 95 145z" fill="#e9bd94" stroke="#8d5c3e" stroke-width="2.5"/>
<path d="M112 121q7-7 14 0M134 121q7-7 14 0" fill="none" stroke="#583e32" stroke-width="3" stroke-linecap="round"/>
<circle cx="118" cy="124" r="2" fill="#583e32"/><circle cx="142" cy="124" r="2" fill="#583e32"/>
<!-- trunk -->
<path d="M130 111c-1 18-14 27-8 43 5 13 22 13 27 2 4-9-2-16-12-17-6-1-9 4-7 8 2 4 8 3 9-1" fill="none" stroke="#8d5c3e" stroke-width="9" stroke-linecap="round"/>
<path d="M130 113c0 17-12 26-7 40" fill="none" stroke="#f4d4b2" stroke-width="2" stroke-linecap="round"/>
<!-- tusks and tilak -->
<path d="M105 148l-11 12 15-4M155 148l11 12-15-4" fill="#fff5df" stroke="#9c754c" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M124 91q6-7 12 0M130 86v13" fill="none" stroke="#9a4b42" stroke-width="3" stroke-linecap="round"/>
<!-- necklace and shoulders -->
<path d="M93 171q37 33 74 0l16 24q-53 36-106 0z" fill="#9a3d3c" stroke="#8d5c3e" stroke-width="2"/>
<path d="M106 177q24 22 48 0M112 187q18 15 36 0" fill="none" stroke="url(#gold)" stroke-width="4" stroke-linecap="round"/>
<circle cx="130" cy="198" r="7" fill="url(#gold)" stroke="#8c632b"/>
<path d="M75 211q55 28 110 0" fill="none" stroke="#b1843e" stroke-width="3" stroke-linecap="round"/>
<g fill="#b1843e"><circle cx="78" cy="210" r="3"/><circle cx="182" cy="210" r="3"/><circle cx="91" cy="217" r="2"/><circle cx="169" cy="217" r="2"/></g>
</svg>'''

COUPLE_SVG = r'''<svg viewBox="0 0 720 440" role="img" aria-label="Whimsical illustrated Maharashtrian bride and groom in traditional wedding attire" xmlns="http://www.w3.org/2000/svg">
<title>Sayali and Prathamesh — Maharashtrian bride and groom illustration</title>
<defs>
 <linearGradient id="arch" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff9e9"/><stop offset="1" stop-color="#f0dfbd"/></linearGradient>
 <linearGradient id="redSaree" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#a82f3e"/><stop offset="1" stop-color="#6e1e30"/></linearGradient>
 <linearGradient id="sherwani" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff2d0"/><stop offset="1" stop-color="#d6bd91"/></linearGradient>
 <linearGradient id="antiqueGold" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#f7df9e"/><stop offset=".5" stop-color="#b7863f"/><stop offset="1" stop-color="#f3d68c"/></linearGradient>
</defs>
<!-- soft arch and floral frame -->
<path d="M92 392V183C92 78 202 26 360 26s268 52 268 157v209z" fill="url(#arch)" stroke="#c6a46a" stroke-width="3"/>
<path d="M116 390V185c0-91 93-137 244-137s244 46 244 137v205" fill="none" stroke="#dfc58e" stroke-width="2" stroke-dasharray="4 8"/>
<g fill="#b78a49" opacity=".8"><circle cx="154" cy="106" r="5"/><circle cx="566" cy="106" r="5"/><circle cx="191" cy="68" r="4"/><circle cx="529" cy="68" r="4"/></g>
<!-- floral sprigs -->
<g stroke="#67805a" stroke-width="3" fill="none" stroke-linecap="round"><path d="M121 310q-31-67-7-116m-2 53q-26-14-31-35m37 58q25-18 29-42M599 310q31-67 7-116m2 53q26-14 31-35m-37 58q-25-18-29-42"/></g>
<g fill="#d68c83"><circle cx="108" cy="193" r="8"/><circle cx="81" cy="212" r="7"/><circle cx="151" cy="224" r="8"/><circle cx="612" cy="193" r="8"/><circle cx="639" cy="212" r="7"/><circle cx="569" cy="224" r="8"/></g>
<!-- groom body -->
<path d="M255 389q3-102 35-129 25-20 70-18 45-2 70 18 32 27 35 129z" fill="url(#sherwani)" stroke="#8b6940" stroke-width="3"/>
<path d="M330 245l30 27 30-27 20 20-32 45h-36l-32-45z" fill="#fff9e8" stroke="#b08a54" stroke-width="2"/>
<path d="M355 271l5 0 4 118h-13z" fill="#bd8b49"/>
<g fill="#9b713c"><circle cx="360" cy="300" r="3"/><circle cx="360" cy="324" r="3"/><circle cx="360" cy="348" r="3"/></g>
<!-- groom face and hair -->
<path d="M314 130q1-62 46-62 45 0 46 62l-5 71q-10 39-41 39t-41-39z" fill="#c98f69" stroke="#77513c" stroke-width="3"/>
<path d="M314 137q-8-63 46-76 54 13 46 76l-12-21q-35-18-68 0z" fill="#382b28"/>
<path d="M326 150q14-10 27 0M367 150q14-10 27 0" fill="none" stroke="#4c3028" stroke-width="4" stroke-linecap="round"/>
<circle cx="340" cy="154" r="3.5" fill="#332722"/><circle cx="381" cy="154" r="3.5" fill="#332722"/>
<path d="M352 168q8 8 15 0M352 185q8 8 16 0" fill="none" stroke="#8b4f45" stroke-width="2.5" stroke-linecap="round"/>
<!-- groom pagdi -->
<path d="M300 117q-5-64 60-74 60 8 61 74l-17-5q-41-27-86 0z" fill="#a33b3b" stroke="#6d2630" stroke-width="3"/>
<path d="M301 102q55-30 118 0M306 116q55-25 109 0" fill="none" stroke="url(#antiqueGold)" stroke-width="7"/>
<path d="M355 42l9-16 12 17-12 22z" fill="#d9b25f" stroke="#8b632f" stroke-width="2"/>
<circle cx="364" cy="45" r="5" fill="#f7e2a6"/>
<!-- groom stole -->
<path d="M321 255l-18 27 33 105 26-4-20-125zM399 255l18 27-33 105-26-4 20-125z" fill="#a43a3b" stroke="#c49b51" stroke-width="3"/>
<path d="M308 287l30 92M412 287l-30 92" stroke="#f3d98f" stroke-width="4"/>
<!-- bride saree/body -->
<path d="M110 389q6-117 44-148 31-20 73-20 45 0 72 22 38 32 43 146z" fill="url(#redSaree)" stroke="#6d2630" stroke-width="3"/>
<path d="M163 240q47 48 110 0l33 30q-63 77-158 0z" fill="#37634e" stroke="#244b3d" stroke-width="3"/>
<path d="M135 276q81 68 174 0l23 28q-91 88-223 0z" fill="none" stroke="url(#antiqueGold)" stroke-width="8"/>
<path d="M119 371q104 24 211 0" fill="none" stroke="#e8c778" stroke-width="7"/>
<path d="M120 383q103 21 209 0" fill="none" stroke="#f5e3a8" stroke-width="2"/>
<!-- bride face -->
<path d="M157 137q0-68 70-68 69 0 70 68l-5 70q-11 43-65 43-54 0-65-43z" fill="#d99b75" stroke="#84543e" stroke-width="3"/>
<path d="M156 151q-12-83 72-91 84 8 72 91l-18-30q-52-29-108 0z" fill="#342724"/>
<path d="M174 164q15-11 29 0M249 164q15-11 29 0" fill="none" stroke="#49302a" stroke-width="4" stroke-linecap="round"/>
<circle cx="188" cy="168" r="3.5" fill="#31231f"/><circle cx="263" cy="168" r="3.5" fill="#31231f"/>
<path d="M216 176q-2 11 4 13M205 198q16 12 32 0" fill="none" stroke="#994f4c" stroke-width="2.5" stroke-linecap="round"/>
<!-- bridal nauvari pallu and head covering -->
<path d="M147 139q-8-88 80-103 80 14 84 103l-20-16q-57-40-123 0z" fill="#a52f3e" stroke="#702435" stroke-width="3"/>
<path d="M157 117q70-47 144 0M155 132q71-43 149 0" fill="none" stroke="url(#antiqueGold)" stroke-width="7"/>
<path d="M151 137q-12 34-2 79l23-5q-13-39 6-68" fill="#a52f3e" stroke="#d4ad66" stroke-width="3"/>
<!-- mundavlya forehead strings -->
<path d="M178 139q36 12 73 0" fill="none" stroke="#fff0d0" stroke-width="2.5"/>
<g fill="#f4e5c5" stroke="#b78b4b" stroke-width="1"><circle cx="184" cy="143" r="3"/><circle cx="195" cy="146" r="3"/><circle cx="207" cy="148" r="3"/><circle cx="219" cy="148" r="3"/><circle cx="231" cy="146" r="3"/><circle cx="243" cy="143" r="3"/></g>
<!-- nath and jewellery -->
<path d="M267 184q12 3 12 14q-5 8-13 1" fill="none" stroke="#f4d784" stroke-width="4" stroke-linecap="round"/>
<circle cx="271" cy="195" r="4" fill="#e9c56e"/>
<path d="M173 209q50 42 100 0M181 220q42 38 84 0" fill="none" stroke="#e8c36f" stroke-width="5" stroke-linecap="round"/>
<path d="M218 244l-8 18 13 10 13-10-8-18z" fill="#e8c36f" stroke="#9a7036" stroke-width="2"/>
<circle cx="223" cy="260" r="5" fill="#fff0ba"/>
<!-- little flower accents at foot -->
<g transform="translate(360 408)" fill="#c68b54"><path d="M0-18q7 10 0 18-7-8 0-18M18 0q-10 7-18 0 8-7 18 0M0 18q-7-10 0-18 7 8 0 18M-18 0q10-7 18 0-8 7-18 0"/><circle r="5" fill="#f3d68c"/></g>
<g fill="#d59b7d"><circle cx="116" cy="402" r="4"/><circle cx="604" cy="402" r="4"/></g>
</svg>'''


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
def make_synthetic_wedding_audio() -> bytes:
    """Create a short, gentle, royalty-free synthesized instrumental loop."""
    sample_rate = 22050
    seconds = 12
    total = sample_rate * seconds
    # A soft drone with a small pentatonic bell motif; deliberately quiet.
    melody = [523.25, 659.25, 783.99, 659.25, 587.33, 659.25]
    samples = bytearray()
    for i in range(total):
        t = i / sample_rate
        # Smooth fade-in/out prevents clicks when the player starts/stops.
        fade = min(1.0, t / 0.35, (seconds - t) / 0.55)
        fade = max(0.0, fade)
        drone = 0.075 * math.sin(2 * math.pi * 130.81 * t)
        drone += 0.035 * math.sin(2 * math.pi * 196.00 * t)
        drone += 0.018 * math.sin(2 * math.pi * 261.63 * t)
        step = int(t // 2)
        note_freq = melody[step % len(melody)]
        note_t = t % 2
        bell_env = math.exp(-2.8 * note_t) * (1.0 - math.exp(-45 * note_t))
        bell = 0.14 * bell_env * (
            math.sin(2 * math.pi * note_freq * t)
            + 0.22 * math.sin(2 * math.pi * note_freq * 2 * t)
        )
        value = max(-1.0, min(1.0, (drone + bell) * fade))
        samples.extend(struct.pack("<h", int(value * 32767)))

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(bytes(samples))
    return buffer.getvalue()


def ics_escape(value: str) -> str:
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace(";", r"\;")
        .replace(",", r"\,")
        .replace("\n", r"\n")
    )


def make_ics(event: dict) -> bytes:
    """Build a calendar event with explicit UTC times for reliable timezone display."""
    start_utc = event["start"].astimezone(timezone.utc)
    end_utc = event["end"].astimezone(timezone.utc)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    uid_seed = f"sayali-prathamesh-{event['key']}"
    uid = hashlib.sha256(uid_seed.encode("utf-8")).hexdigest()[:24] + "@wedding-invitation"
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Sayali and Prathamesh//Wedding Invitation//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{stamp}",
        f"DTSTART:{start_utc.strftime('%Y%m%dT%H%M%SZ')}",
        f"DTEND:{end_utc.strftime('%Y%m%dT%H%M%SZ')}",
        f"SUMMARY:{ics_escape(event['title'])} — Sayali & Prathamesh",
        f"DESCRIPTION:{ics_escape(event['description'] + ' Venue: ' + VENUE)}",
        f"LOCATION:{ics_escape(VENUE)}",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return ("\r\n".join(lines) + "\r\n").encode("utf-8")


def get_admin_password() -> tuple[str, bool]:
    """Read password from Streamlit secrets or environment; return whether configured."""
    configured = False
    password = ""
    try:
        secret_value = st.secrets.get("ADMIN_PASSWORD", "")
        if secret_value:
            password = str(secret_value)
            configured = True
    except Exception:
        pass
    env_value = os.getenv("ADMIN_PASSWORD") or os.getenv("WEDDING_ADMIN_PASSWORD")
    if env_value:
        password = env_value
        configured = True
    return password, configured


def append_rsvp(row: dict) -> None:
    RSVP_FILE.parent.mkdir(parents=True, exist_ok=True)
    file_exists = RSVP_FILE.exists() and RSVP_FILE.stat().st_size > 0
    fieldnames = [
        "guest_name",
        "attending",
        "number_of_guests",
        "events_attending",
        "blessings_message",
        "submitted_at_ist",
    ]
    with RSVP_FILE.open("a", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def read_rsvp_bytes() -> bytes | None:
    if not RSVP_FILE.exists() or RSVP_FILE.stat().st_size == 0:
        return None
    return RSVP_FILE.read_bytes()


def section_heading(kicker: str, heading: str, subtitle: str = "") -> str:
    return f"""
    <div class="section-heading">
      <div class="section-kicker">{html.escape(kicker)}</div>
      <h2>{html.escape(heading)}</h2>
      {f'<p>{html.escape(subtitle)}</p>' if subtitle else ''}
      <div class="heading-rule"><span>✦</span></div>
    </div>
    """


# -----------------------------------------------------------------------------
# Streamlit shell and custom styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Sayali & Prathamesh | Wedding Invitation",
    page_icon="💍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=Poppins:wght@300;400;500;600&display=swap');
:root {
  --maroon: #6e1f31;
  --deep-maroon: #4a1524;
  --cream: #fbf6eb;
  --ivory: #fffdf7;
  --gold: #b68a47;
  --soft-gold: #dfc58f;
  --ink: #48342d;
  --muted: #806f62;
}
html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }
.stApp {
  background:
    radial-gradient(circle at 8% 5%, rgba(218,190,135,.18), transparent 24rem),
    radial-gradient(circle at 93% 26%, rgba(141,55,65,.07), transparent 25rem),
    linear-gradient(180deg, #fffaf0 0%, #f8f0e2 45%, #fffaf2 100%);
  color: var(--ink);
}
header[data-testid="stHeader"], .stAppHeader, #MainMenu, footer, .stDeployButton,
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
.block-container { max-width: 930px !important; padding: 1.25rem 1.15rem 3rem !important; }
.stMarkdown, [data-testid="stMarkdownContainer"] { color: var(--ink); }
.hero-shell {
  position: relative; overflow: hidden; text-align: center;
  padding: 2.1rem 1.25rem 2rem; margin: .4rem 0 1.2rem;
  border: 1px solid rgba(182,138,71,.48); border-radius: 28px;
  background: linear-gradient(145deg, rgba(255,253,247,.97), rgba(250,241,222,.94));
  box-shadow: 0 18px 55px rgba(81,42,30,.08), inset 0 0 0 7px rgba(255,255,255,.48);
}
.hero-shell:before, .hero-shell:after { content: '✧'; position:absolute; color:rgba(182,138,71,.45); font-size:2.3rem; }
.hero-shell:before { left:1rem; top:1rem; }
.hero-shell:after { right:1rem; bottom:.8rem; }
.blessing { color:var(--maroon); font-size:.82rem; letter-spacing:.22em; font-weight:600; margin:.55rem 0 1rem; }
.hero-eyebrow { color:var(--gold); font-size:.72rem; letter-spacing:.26em; text-transform:uppercase; margin-top:1rem; }
.hero-title { font-family:'Playfair Display',serif; color:var(--maroon); font-size:clamp(2.65rem, 8vw, 5rem); line-height:1.04; margin:.45rem 0 .35rem; font-weight:500; }
.hero-amp { color:var(--gold); font-style:italic; font-size:.78em; }
.hero-subtitle { color:#80695c; font-size:.9rem; letter-spacing:.11em; text-transform:uppercase; margin:.4rem 0 1rem; }
.gold-divider { display:flex; align-items:center; justify-content:center; gap:.7rem; color:var(--gold); margin:.85rem auto; }
.gold-divider:before, .gold-divider:after { content:''; width:72px; height:1px; background:linear-gradient(90deg, transparent, var(--gold)); }
.gold-divider:after { transform:scaleX(-1); }
.hero-invite { color:#755d4f; font-family:'Playfair Display',serif; font-style:italic; font-size:1.18rem; line-height:1.65; max-width:620px; margin:.6rem auto 0; }
.section-heading { text-align:center; padding:2.25rem 0 1rem; }
.section-kicker { color:var(--gold); letter-spacing:.25em; text-transform:uppercase; font-size:.68rem; font-weight:600; }
.section-heading h2 { font-family:'Playfair Display',serif; color:var(--maroon); font-size:clamp(1.9rem,5vw,2.7rem); font-weight:500; margin:.25rem 0 .45rem; }
.section-heading p { color:var(--muted); font-size:.84rem; margin:0 auto; max-width:590px; }
.heading-rule { color:var(--gold); margin:.6rem auto 0; max-width:170px; display:flex; align-items:center; gap:.55rem; }
.heading-rule:before,.heading-rule:after { content:''; height:1px; flex:1; background:#d8bd87; }
.music-panel { display:flex; align-items:center; gap:.9rem; padding:.85rem 1rem; margin:1rem auto 1.5rem; max-width:620px; border:1px solid rgba(182,138,71,.3); border-radius:18px; background:rgba(255,253,247,.78); }
.music-icon { width:42px; height:42px; flex:0 0 42px; border-radius:50%; display:grid; place-items:center; color:#fff8e7; background:var(--maroon); font-size:1.15rem; }
.music-copy { flex:1; min-width:0; }
.music-title { color:var(--maroon); font-family:'Playfair Display',serif; font-size:1rem; }
.music-note { color:var(--muted); font-size:.7rem; }
[data-testid="stAudio"] { width:100%; min-width:0; }
.countdown-wrap { background:linear-gradient(135deg,#681f31,#481522); color:#fff5df; border-radius:24px; padding:1.2rem 1rem 1.3rem; border:1px solid #b88d4e; box-shadow:0 14px 35px rgba(76,25,36,.18); }
.countdown-label { text-align:center; color:#e7cf9f; text-transform:uppercase; letter-spacing:.22em; font:600 .68rem 'Poppins',sans-serif; }
.countdown-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.5rem; margin-top:1rem; }
.countdown-unit { text-align:center; padding:.65rem .2rem; border-right:1px solid rgba(230,204,151,.23); }
.countdown-unit:last-child { border:0; }
.countdown-number { color:#fff7e9; display:block; font:500 clamp(1.7rem,5vw,2.8rem) 'Playfair Display',serif; line-height:1; }
.countdown-caption { display:block; color:#e1c99a; font:500 .62rem 'Poppins',sans-serif; letter-spacing:.16em; text-transform:uppercase; margin-top:.5rem; }
.countdown-foot { text-align:center; font:.72rem 'Poppins',sans-serif; color:#e9d5ad; margin-top:.8rem; }
.event-card { height:100%; min-height:280px; background:linear-gradient(160deg,#fffdf8,#f7ecd7); border:1px solid rgba(182,138,71,.55); border-radius:22px; padding:1.4rem 1.2rem; box-shadow:0 12px 28px rgba(87,52,32,.07); position:relative; overflow:hidden; }
.event-card:after { content:'✧'; position:absolute; right:1rem; bottom:.1rem; color:rgba(182,138,71,.16); font-size:5rem; }
.event-symbol { color:var(--gold); font-size:1.8rem; }
.event-eyebrow { color:#a17a43; font-size:.65rem; letter-spacing:.2em; text-transform:uppercase; margin:.5rem 0; }
.event-title { color:var(--maroon); font:500 1.55rem 'Playfair Display',serif; margin:.2rem 0 .65rem; }
.event-date { color:#60463a; font-size:.79rem; font-weight:600; }
.event-time { color:var(--maroon); font-size:.84rem; margin:.3rem 0 .85rem; }
.event-description { color:var(--muted); font-size:.75rem; line-height:1.6; min-height:42px; }
.event-venue { border-top:1px solid rgba(182,138,71,.25); padding-top:.75rem; margin-top:.75rem; color:#705b4e; font-size:.72rem; line-height:1.5; }
.venue-panel { text-align:center; padding:1.5rem 1.2rem; border:1px solid rgba(182,138,71,.45); border-radius:22px; background:rgba(255,253,247,.86); }
.venue-title { color:var(--maroon); font:500 1.4rem 'Playfair Display',serif; margin:.35rem 0; }
.venue-address { color:var(--muted); font-size:.82rem; line-height:1.7; }
a.gold-button, a.gold-button:visited { display:inline-block; background:var(--maroon); color:#fff7e9 !important; text-decoration:none !important; padding:.78rem 1.25rem; border:1px solid var(--gold); border-radius:999px; font:500 .78rem 'Poppins',sans-serif; letter-spacing:.04em; margin-top:.95rem; transition:all .2s ease; }
a.gold-button:hover { background:#8b3143; transform:translateY(-1px); }
.couple-frame { max-width:660px; margin:.2rem auto 0; padding:.5rem; border:1px solid rgba(182,138,71,.35); border-radius:26px; background:rgba(255,253,247,.65); box-shadow:0 12px 32px rgba(87,52,32,.06); }
.couple-frame svg, .ganesha-frame svg { display:block; width:100%; height:auto; }
.ganesha-frame { width:min(170px,48vw); margin:0 auto; }
.form-shell { background:rgba(255,253,247,.92); border:1px solid rgba(182,138,71,.4); border-radius:22px; padding:1rem 1.2rem 1.25rem; box-shadow:0 14px 35px rgba(87,52,32,.06); }
div[data-testid="stForm"] { background:rgba(255,253,247,.92); border:1px solid rgba(182,138,71,.4); border-radius:22px; padding:1.1rem 1.2rem 1.25rem; box-shadow:0 14px 35px rgba(87,52,32,.06); }
.stTextInput label, .stTextArea label, .stSelectbox label, .stNumberInput label, .stRadio label, .stCheckbox label { color:#60483d !important; font-size:.8rem !important; }
.stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"], .stNumberInput input { background:#fffdf8 !important; border-color:#d8bd87 !important; border-radius:11px !important; }
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button { border-radius:999px !important; background:var(--maroon) !important; color:#fff7e9 !important; border:1px solid var(--gold) !important; padding:.62rem 1.15rem !important; font-family:'Poppins',sans-serif !important; font-size:.78rem !important; font-weight:500 !important; transition:all .18s ease; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] button:hover { background:#8b3143 !important; border-color:#d9bb7b !important; }
div[data-testid="stAlert"] { border-radius:14px; }
.footer-card { text-align:center; margin-top:2.5rem; padding:1.7rem 1rem; border-top:1px solid rgba(182,138,71,.35); color:#806d5f; }
.footer-names { color:var(--maroon); font:500 1.7rem 'Playfair Display',serif; }
.footer-note { font-size:.72rem; letter-spacing:.08em; margin-top:.4rem; }
.small-note { color:#877568; font-size:.7rem; line-height:1.55; }
@media (max-width:640px) {
 .block-container { padding: .55rem .7rem 2rem !important; }
 [data-testid="stHorizontalBlock"] { flex-wrap:wrap !important; gap:.8rem !important; }
 [data-testid="stHorizontalBlock"] > [data-testid="column"] { flex:1 1 100% !important; width:100% !important; min-width:100% !important; }
 .hero-shell { padding:1.3rem .85rem 1.4rem; border-radius:20px; }
 .blessing { letter-spacing:.15em; font-size:.72rem; }
 .hero-invite { font-size:1.02rem; }
 .countdown-wrap { padding:1rem .5rem; border-radius:18px; }
 .countdown-grid { gap:0; }
 .countdown-unit { padding:.5rem .05rem; }
 .countdown-caption { font-size:.53rem; letter-spacing:.1em; }
 .music-panel { padding:.7rem; }
 .event-card { min-height:0; margin-bottom:.65rem; }
 .form-shell { padding:.65rem .75rem 1rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Sidebar: private guest-list download
# -----------------------------------------------------------------------------
admin_password, password_configured = get_admin_password()
with st.sidebar:
    st.markdown("### ✦ Couple's private area")
    st.caption("Guest-list access for Sayali & Prathamesh")
    admin_entry = st.text_input("Admin password", type="password", key="admin_password_entry")
    admin_unlocked = password_configured and bool(admin_entry) and hmac.compare_digest(admin_entry, admin_password)
    if admin_unlocked:
        rsvp_bytes = read_rsvp_bytes()
        if rsvp_bytes:
            st.success("Access granted.")
            st.download_button(
                "Download guest list (CSV)",
                data=rsvp_bytes,
                file_name="sayali-prathamesh-rsvp-list.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("No RSVP entries have been received yet.")
    elif not password_configured:
        st.warning("Set ADMIN_PASSWORD in Streamlit Secrets before sharing this app publicly.")
    elif admin_entry:
        st.error("Incorrect password.")
    st.markdown("---")
    st.caption("Privacy note: RSVP entries are visible only to the couple through this protected section.")


# -----------------------------------------------------------------------------
# Hero
# -----------------------------------------------------------------------------
if (APP_DIR / "ganesha.png").exists():
    st.image(str(APP_DIR / "ganesha.png"), width=150, caption=None)
else:
    st.markdown(f'<div class="ganesha-frame">{GANESHA_SVG}</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="hero-shell">
      <div class="blessing">|| Shree Ganeshaya Namah ||</div>
      <div class="hero-eyebrow">With the blessings of our families</div>
      <h1 class="hero-title">Sayali <span class="hero-amp">&</span><br>Prathamesh</h1>
      <div class="gold-divider">✦</div>
      <div class="hero-subtitle">Request the pleasure of your presence</div>
      <p class="hero-invite">Two hearts, two families, and one beautiful beginning.<br>
      Join us as we celebrate love, laughter and a lifetime of togetherness.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Music player: use an uploaded MP3 where present, otherwise synthesize a gentle loop.
music_path = APP_DIR / "wedding_music.mp3"
with st.container():
    st.markdown(
        '<div class="music-panel"><div class="music-icon">♫</div><div class="music-copy"><div class="music-title">A little melody for the celebration</div><div class="music-note">Press play for a soft instrumental welcome</div></div></div>',
        unsafe_allow_html=True,
    )
    if music_path.exists():
        st.audio(str(music_path), format="audio/mp3")
    else:
        st.audio(make_synthetic_wedding_audio(), format="audio/wav")
        st.caption("Using a gentle synthesized instrumental. To use your own music, add `wedding_music.mp3` beside `app.py` and redeploy.")


# -----------------------------------------------------------------------------
# Countdown: client-side JavaScript updates every second in its own iframe.
# -----------------------------------------------------------------------------
st.markdown(section_heading("A moment to remember", "The countdown", "Counting down to our wedding muhurta"), unsafe_allow_html=True)
countdown_html = r"""
<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="margin:0;background:transparent">
<div class="countdown-wrap">
  <div class="countdown-label">Until we say 'I do'</div>
  <div class="countdown-grid">
    <div class="countdown-unit"><span class="countdown-number" id="days">--</span><span class="countdown-caption">Days</span></div>
    <div class="countdown-unit"><span class="countdown-number" id="hours">--</span><span class="countdown-caption">Hours</span></div>
    <div class="countdown-unit"><span class="countdown-number" id="minutes">--</span><span class="countdown-caption">Minutes</span></div>
    <div class="countdown-unit"><span class="countdown-number" id="seconds">--</span><span class="countdown-caption">Seconds</span></div>
  </div>
  <div class="countdown-foot" id="countdown-foot">Sunday · 27 December 2026 · 12:08 PM IST</div>
</div>
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500&family=Poppins:wght@400;500;600&display=swap');
.countdown-wrap{background:linear-gradient(135deg,#681f31,#481522);color:#fff5df;border-radius:24px;padding:1.2rem 1rem 1.3rem;border:1px solid #b88d4e;box-shadow:0 14px 35px rgba(76,25,36,.18);font-family:'Poppins',sans-serif}
.countdown-label{text-align:center;color:#e7cf9f;text-transform:uppercase;letter-spacing:.22em;font-size:.68rem;font-weight:600}
.countdown-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:.5rem;margin-top:1rem}
.countdown-unit{text-align:center;padding:.65rem .2rem;border-right:1px solid rgba(230,204,151,.23)}.countdown-unit:last-child{border:0}
.countdown-number{color:#fff7e9;display:block;font:500 clamp(1.7rem,5vw,2.8rem) 'Playfair Display',serif;line-height:1}
.countdown-caption{display:block;color:#e1c99a;font:500 .62rem 'Poppins',sans-serif;letter-spacing:.16em;text-transform:uppercase;margin-top:.5rem}
.countdown-foot{text-align:center;font:.72rem 'Poppins',sans-serif;color:#e9d5ad;margin-top:.8rem}
@media(max-width:480px){.countdown-wrap{padding:1rem .45rem}.countdown-grid{gap:0}.countdown-unit{padding:.55rem .05rem}.countdown-caption{font-size:.53rem;letter-spacing:.1em}}
</style>
<script>
(function(){
  const target = new Date('2026-12-27T12:08:00+05:30').getTime();
  const ids = ['days','hours','minutes','seconds'];
  function tick(){
    const now = Date.now();
    let diff = Math.max(0, target-now);
    const values = [Math.floor(diff/86400000), Math.floor((diff%86400000)/3600000), Math.floor((diff%3600000)/60000), Math.floor((diff%60000)/1000)];
    ids.forEach((id,i)=>{const el=document.getElementById(id); if(el) el.textContent=String(values[i]).padStart(2,'0');});
    if(now>=target){const foot=document.getElementById('countdown-foot'); if(foot) foot.textContent='The celebration has begun — welcome!';}
  }
  tick(); setInterval(tick,1000);
})();
</script>
</body></html>
"""
components.html(countdown_html, height=190, scrolling=False)


# -----------------------------------------------------------------------------
# Couple illustration
# -----------------------------------------------------------------------------
st.markdown(section_heading("A celebration of love", "Together with our families", "An invitation filled with warmth, tradition and heartfelt blessings"), unsafe_allow_html=True)
if (APP_DIR / "couple.png").exists():
    st.image(str(APP_DIR / "couple.png"), use_container_width=True, caption="Sayali & Prathamesh")
else:
    st.markdown(f'<div class="couple-frame">{COUPLE_SVG}</div>', unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Event cards and .ics downloads
# -----------------------------------------------------------------------------
st.markdown(section_heading("Save the dates", "Our wedding celebrations", "We would be delighted to celebrate these special moments with you"), unsafe_allow_html=True)
cols = st.columns(2, gap="medium")
for col, event in zip(cols, EVENTS):
    with col:
        card_html = f"""
        <div class="event-card">
          <div class="event-symbol">{event['symbol']}</div>
          <div class="event-eyebrow">{html.escape(event['eyebrow'])}</div>
          <div class="event-title">{html.escape(event['title'])}</div>
          <div class="event-date">{html.escape(event['date_label'])}</div>
          <div class="event-time">{html.escape(event['time_label'])}</div>
          <div class="event-description">{html.escape(event['description'])}</div>
          <div class="event-venue"><strong>Venue</strong><br>{html.escape(VENUE)}</div>
        </div>
        """
        st.markdown(card_html, unsafe_allow_html=True)
        st.download_button(
            f"Add {event['title']} to calendar",
            data=make_ics(event),
            file_name=f"{event['key']}-sayali-prathamesh.ics",
            mime="text/calendar",
            key=f"download_{event['key']}",
            use_container_width=True,
        )


# -----------------------------------------------------------------------------
# Venue and map link
# -----------------------------------------------------------------------------
st.markdown(section_heading("The celebration address", "Where to find us", "Your presence is the most precious gift"), unsafe_allow_html=True)
st.markdown(
    f"""
    <div class="venue-panel">
      <div style="color:#b68a47;font-size:1.5rem">⌖</div>
      <div class="venue-title">Diwanji Mangal Karyalaya</div>
      <div class="venue-address">Latur, Maharashtra, India<br>We look forward to welcoming you.</div>
      <a class="gold-button" href="{MAPS_URL}" target="_blank" rel="noopener noreferrer">Open in Google Maps ↗</a>
    </div>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# RSVP form
# -----------------------------------------------------------------------------
st.markdown(section_heading("Kindly reply", "Will you join us?", "Please share your response so we can welcome you with care"), unsafe_allow_html=True)
with st.form("wedding_rsvp_form", clear_on_submit=True):
    guest_name = st.text_input("Guest name *", placeholder="Enter your full name")
    attending_label = st.radio(
        "Will you be attending? *",
        options=["Yes, happily!", "Sorry, unable to attend"],
        horizontal=True,
    )
    if attending_label == "Yes, happily!":
        number_of_guests = st.number_input("Number of guests (including you)", min_value=1, max_value=20, value=1, step=1)
    else:
        number_of_guests = 0
        st.caption("Thank you for letting us know. You can still leave a blessing below.")

    st.markdown("**Which celebrations will you attend?**")
    haldi_attending = st.checkbox("Haldi & Sangeet · 26 December")
    wedding_attending = st.checkbox("Wedding Ceremony · 27 December")
    blessings = st.text_area("Blessings or a message for the couple", placeholder="Share your good wishes…", max_chars=1000, height=100)
    submitted = st.form_submit_button("Send RSVP", use_container_width=True)

    if submitted:
        if not guest_name.strip():
            st.error("Please enter your name before submitting.")
        else:
            selected_events = []
            if haldi_attending:
                selected_events.append("Haldi & Sangeet")
            if wedding_attending:
                selected_events.append("Wedding Ceremony")
            attending = "Yes" if attending_label == "Yes, happily!" else "No"
            row = {
                "guest_name": guest_name.strip(),
                "attending": attending,
                "number_of_guests": int(number_of_guests),
                "events_attending": "; ".join(selected_events),
                "blessings_message": blessings.strip(),
                "submitted_at_ist": datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S %Z"),
            }
            try:
                append_rsvp(row)
                st.session_state["rsvp_success"] = True
                st.balloons()
            except OSError as exc:
                st.error(f"We couldn't save your RSVP on this server. Please contact the couple directly. ({exc})")

if st.session_state.pop("rsvp_success", False):
    st.success("Your RSVP has been received. Thank you for being part of our celebration!")


# -----------------------------------------------------------------------------
# Closing note and data-storage caveat
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="footer-card">
      <div style="color:#b68a47;letter-spacing:.3em">✦ &nbsp; ✧ &nbsp; ✦</div>
      <div class="footer-names">Sayali & Prathamesh</div>
      <div class="footer-note">WITH LOVE, GRATITUDE & THE BLESSINGS OF OUR FAMILIES</div>
      <div style="font-family:'Playfair Display',serif;font-style:italic;margin-top:1.15rem;color:#8a6f5e">Your presence will make our day more beautiful.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("For the couple: hosting and RSVP storage note"):
    st.markdown(
        """
        - Add `ganesha.png`, `couple.png`, or `wedding_music.mp3` beside `app.py` to replace the built-in artwork/audio.
        - Set `ADMIN_PASSWORD` in Streamlit Community Cloud → **App settings → Secrets**, for example:

          ```toml
          ADMIN_PASSWORD = "use-a-long-unique-password"
          ```

        - RSVP submissions are appended to `rsvp_list.csv` in the app directory. This works for a local run, but Streamlit Community Cloud's app filesystem should not be treated as durable storage. A restart, rebuild, or redeployment can mean local files are not retained. For a live guest list that must persist, connect a database or Google Sheets before relying on online RSVPs.
        - Calendar invite end times are editable planning defaults in `EVENTS`: 9:00 PM for Haldi & Sangeet, and 2:08 PM for the wedding ceremony.
        """
    )