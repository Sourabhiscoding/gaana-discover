import streamlit as st
import anthropic
import json

st.set_page_config(
    page_title="Gaana Discover",
    page_icon="🎵",
    layout="centered",
)

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background: #080810;
    color: #F5F0E8;
}

/* mood bg injection via JS */
#mood-bg {
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    z-index: -1;
    transition: background 1.5s ease;
    background: radial-gradient(ellipse at 30% 20%, #1a0a2e 0%, #080810 60%);
}

.brand {
    text-align: center;
    padding: 2.5rem 0 0.5rem;
}
.brand .logo {
    font-family: 'Syne', sans-serif;
    font-size: 2.6rem;
    font-weight: 800;
    letter-spacing: -1px;
    color: #F5F0E8;
}
.brand .logo span { color: #FF3D00; }
.brand .tagline {
    font-size: 0.9rem;
    color: #666;
    margin-top: 0.25rem;
    letter-spacing: 0.05em;
}

.mood-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    color: #FF3D00;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
    margin-top: 2rem;
}

.chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 1.25rem;
}
.chip {
    background: #12121f;
    border: 1px solid #2a2a3a;
    border-radius: 20px;
    padding: 0.35rem 0.9rem;
    font-size: 0.8rem;
    color: #aaa;
    cursor: pointer;
    transition: all 0.2s;
}
.chip:hover { border-color: #FF3D00; color: #FF3D00; }

/* rec cards */
.rec-header {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    color: #FF3D00;
    text-transform: uppercase;
    margin: 2rem 0 1rem;
    border-top: 1px solid #1a1a2a;
    padding-top: 1.5rem;
}

.rec-card {
    background: #0f0f1c;
    border: 1px solid #1e1e30;
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 0.75rem;
    position: relative;
    transition: border-color 0.2s;
}
.rec-card:hover { border-color: #FF3D00; }

.rec-card .track-name {
    font-family: 'Syne', sans-serif;
    font-size: 1.05rem;
    font-weight: 700;
    color: #F5F0E8;
    margin: 0 0 0.15rem;
}
.rec-card .artist-name {
    font-size: 0.85rem;
    color: #FF3D00;
    margin: 0 0 0.6rem;
    font-weight: 500;
}
.rec-card .why {
    font-size: 0.82rem;
    color: #888;
    line-height: 1.6;
    margin: 0 0 0.75rem;
}
.rec-card .tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
}
.rec-card .tag {
    background: #1a1a2e;
    border-radius: 6px;
    padding: 0.2rem 0.55rem;
    font-size: 0.72rem;
    color: #666;
}
.rec-card .rank {
    position: absolute;
    top: 1.25rem; right: 1.5rem;
    font-family: 'Syne', sans-serif;
    font-size: 1.5rem;
    font-weight: 800;
    color: #1e1e30;
}

.mood-detected {
    background: #0f0f1c;
    border: 1px solid #1e1e30;
    border-left: 3px solid #FF3D00;
    border-radius: 0 10px 10px 0;
    padding: 0.75rem 1rem;
    margin-bottom: 1.5rem;
    font-size: 0.85rem;
    color: #aaa;
}
.mood-detected strong { color: #F5F0E8; }

.why-ai {
    background: #080d0f;
    border: 1px solid #0a2010;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-top: 1.5rem;
    font-size: 0.82rem;
    color: #4a8;
    line-height: 1.6;
}
.why-ai strong { color: #5fca88; }

.footer {
    text-align: center;
    padding: 2rem 0 1rem;
    font-size: 0.75rem;
    color: #333;
}
</style>

<div id="mood-bg"></div>
""", unsafe_allow_html=True)

# ── Brand header ──────────────────────────────────────────────
st.markdown("""
<div class="brand">
  <div class="logo">gaana <span>discover</span></div>
  <div class="tagline">TELL US YOUR VIBE · WE FIND THE MUSIC</div>
</div>
""", unsafe_allow_html=True)

# ── API key (sidebar) ─────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Setup")
    api_key = st.text_input("Anthropic API Key", type="password",
                            help="Get from console.anthropic.com")
    st.markdown("---")
    st.markdown("**About this MVP**")
    st.markdown("""
Gaana Discover uses Claude to understand the *intent* and *context* behind your mood — not just keywords.

Traditional recommendation systems match tags. This understands you.
    """)
    st.markdown("---")
    st.markdown("**Why AI?**")
    st.markdown("""
- Rule-based: maps "happy" → pop songs  
- AI: understands "post-exam relief, driving home at night" as a distinct emotional state
    """)
    st.caption("Gaana PM Graduation Project · Jun 2026")

# ── Quick mood chips ──────────────────────────────────────────
st.markdown('<div class="mood-label">Try a vibe</div>', unsafe_allow_html=True)

chips = [
    "Post-exam relief, windows down 🚗",
    "Late night coding session ☕",
    "Sunday morning chai and nostalgia ☀️",
    "Heartbreak but make it cinematic 💔",
    "Pre-gym pump up 💪",
    "Melancholic monsoon mood 🌧️",
    "Desi wedding energy 🎉",
    "Exploring new indie artists 🎸",
]

# Display chips as clickable buttons in rows
cols = st.columns(4)
selected_chip = None
for i, chip in enumerate(chips):
    if cols[i % 4].button(chip, key=f"chip_{i}", use_container_width=True):
        selected_chip = chip

# ── Main input ────────────────────────────────────────────────
st.markdown('<div class="mood-label">Or describe your vibe</div>', unsafe_allow_html=True)

default_val = selected_chip if selected_chip else ""
mood_input = st.text_area(
    "",
    value=default_val,
    height=100,
    placeholder="e.g. It's Friday evening, I just submitted a big project, feeling relieved and want something that feels like fresh air...",
    label_visibility="collapsed"
)

col1, col2 = st.columns([3, 1])
with col2:
    discover_btn = st.button("✦ Discover", type="primary", use_container_width=True)

# ── Discovery logic ───────────────────────────────────────────
if discover_btn:
    if not api_key:
        st.error("Add your Anthropic API key in the sidebar to continue.")
    elif not mood_input.strip():
        st.info("Describe a vibe above — anything works!")
    else:
        with st.spinner("Reading your vibe..."):

            SYSTEM = """You are Gaana Discover — an AI music recommendation engine for Indian listeners.
You understand the emotional, contextual, and cultural nuance behind a user's described mood and recommend music accordingly.

You must respond ONLY with valid JSON, no markdown, no preamble.

Return this exact structure:
{
  "mood_detected": "<short poetic label for the detected mood, max 8 words>",
  "mood_color": "<a hex color that represents this mood visually, e.g. #2d1b4e for melancholic>",
  "mood_summary": "<1 sentence interpreting the emotional state behind the vibe>",
  "recommendations": [
    {
      "rank": 1,
      "track": "<Song name>",
      "artist": "<Artist name>",
      "language": "<Hindi/Punjabi/Tamil/English/etc>",
      "genre": "<genre>",
      "why": "<2 sentences: why this song matches THIS specific vibe, not generic>",
      "tags": ["<tag1>", "<tag2>", "<tag3>"]
    }
  ],
  "why_ai_wins": "<2 sentences: why a traditional tag-based system would have failed to make these specific recommendations for this vibe>"
}

Rules:
- Give exactly 6 recommendations
- Mix languages (Hindi, Punjabi, English, regional) where appropriate
- Include a mix of well-known and lesser-known artists
- The 'why' must reference the user's specific described context, not be generic
- Prioritize Indian artists and music
- mood_color should be a hex that feels right for the emotion (dark purple for melancholy, warm orange for energy, etc.)"""

            USER = f"My vibe: {mood_input}"

            try:
                client = anthropic.Anthropic(api_key=api_key)
                msg = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1500,
                    system=SYSTEM,
                    messages=[{"role": "user", "content": USER}]
                )

                raw = msg.content[0].text.strip()
                if raw.startswith("```"):
                    raw = raw.split("```")[1]
                    if raw.startswith("json"):
                        raw = raw[4:]
                data = json.loads(raw)

                # Inject mood color into background via JS
                mood_color = data.get("mood_color", "#1a0a2e")
                st.markdown(f"""
<script>
document.getElementById('mood-bg').style.background =
  'radial-gradient(ellipse at 30% 20%, {mood_color}55 0%, #080810 60%)';
</script>
""", unsafe_allow_html=True)

                # Mood detected banner
                st.markdown(f"""
<div class="mood-detected">
  <strong>Vibe detected:</strong> {data.get('mood_detected','')} &nbsp;·&nbsp; {data.get('mood_summary','')}
</div>
""", unsafe_allow_html=True)

                # Recommendations
                st.markdown('<div class="rec-header">Your discoveries</div>', unsafe_allow_html=True)

                for rec in data.get("recommendations", []):
                    tags_html = "".join([f'<span class="tag">{t}</span>' for t in rec.get("tags", [])])
                    st.markdown(f"""
<div class="rec-card">
  <div class="rank">{rec['rank']:02d}</div>
  <div class="track-name">{rec.get('track','')}</div>
  <div class="artist-name">{rec.get('artist','')} · {rec.get('language','')} · {rec.get('genre','')}</div>
  <div class="why">{rec.get('why','')}</div>
  <div class="tags">{tags_html}</div>
</div>
""", unsafe_allow_html=True)

                # Why AI wins
                st.markdown(f"""
<div class="why-ai">
  <strong>🤖 Why AI makes this possible:</strong><br>{data.get('why_ai_wins','')}
</div>
""", unsafe_allow_html=True)

            except json.JSONDecodeError as e:
                st.error(f"Parse error: {e}")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# ── Footer ────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
  Gaana Discover · AI-Native Music Discovery MVP · PM Graduation Project 2026
</div>
""", unsafe_allow_html=True)
