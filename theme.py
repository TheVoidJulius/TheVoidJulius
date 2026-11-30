"""Shared holo look: fonts and the animated foil / shine / background defs."""

FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'SFMono-Regular', Menlo, monospace"


def foil_defs(uid, w, h):
    """Defines #foil{uid}, #shine{uid} and #bg{uid}."""
    return f"""
    <linearGradient id="foil{uid}" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#00f5d4"/>
      <stop offset=".25" stop-color="#4cc9f0"/>
      <stop offset=".5" stop-color="#c77dff"/>
      <stop offset=".75" stop-color="#f15bb5"/>
      <stop offset="1" stop-color="#00f5d4"/>
      <animateTransform attributeName="gradientTransform" type="rotate"
        values="0 {w / 2} {h / 2};360 {w / 2} {h / 2}" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="shine{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset=".45" stop-color="#fff" stop-opacity="0"/>
      <stop offset=".5" stop-color="#fff" stop-opacity=".22"/>
      <stop offset=".55" stop-color="#fff" stop-opacity="0"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
      <animate attributeName="x1" values="-1.2;1" dur="4.5s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="-.2;2" dur="4.5s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="bg{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#121826"/>
      <stop offset="1" stop-color="#0a0e17"/>
    </linearGradient>"""
