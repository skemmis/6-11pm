"""Generate a power-up manga panel with Gemini's image model.
Usage: GEMINI_API_KEY=... python3 gemini_panel.py LEVEL REF_IMAGE OUT [MODEL]
The key is read from the environment and never written to disk."""
import sys, os, json, base64, urllib.request

STYLE = ("Black-and-white Japanese manga panel in the style of Dragon Ball Z: bold black ink lines, "
         "screentone shading, pure black background, white speed lines. Strictly monochrome, no colour at all. "
         "No text, no speech bubbles, no sound effects, no borders. Square composition, the figure centred.")
LEVELS = {
    1: "Draw the man in the reference photo, Donald Trump, recognisable, in a dark suit at a lectern. "
       "A faint white aura has just begun to flicker around his shoulders. Calm, a hint of resolve.",
    2: "Draw the man in the reference photo, Donald Trump, recognisable, in a dark suit. He is powering up: "
       "his hair is starting to lift and spike upward, a strong white flame aura surges around him, small sparks crackle, "
       "his jaw is clenched and his eyes narrowed.",
    3: "Draw the same man as in both reference images, Donald Trump, a man in his late seventies, with his own face clearly recognisable, "
       "still wearing his dark suit jacket, white shirt and tie (not a martial-arts outfit, not an anime hero's body). "
       "Draw him in the same ink style as the second reference image, raising his right fist high exactly as in the first reference photo. "
       "He has gone fully Super Saiyan: huge spiky glowing white hair swept upward, an explosive white flame aura, "
       "crackling lightning around him, dust and debris rising, a fierce shout. Heroic low angle.",
    31: "Draw the same man as in both reference images, Donald Trump, a man in his late seventies, with his own face clearly recognisable, "
       "still wearing his dark suit jacket, white shirt and tie (not a martial-arts outfit, not an anime hero's body). "
       "Draw him in the same ink style as the second reference image, raising his right fist high exactly as in the first reference photo. "
       "His hair keeps its own familiar swept-over shape, NOT spiky and NOT anime hair: it is only lifted and streaming upward a little in the rush of energy, and glowing white. "
       "A powerful white flame aura surrounds him, a few crackles of lightning, dust rising. A fierce shout. Heroic low angle.",
    32: "Draw the same man as in both reference images, Donald Trump, a man in his late seventies, with his own face clearly recognisable, "
       "still wearing his dark suit jacket, white shirt and tie (not a martial-arts outfit, not an anime hero's body). "
       "Draw him in the same ink style as the second reference image, raising his right fist high exactly as in the first reference photo. "
       "His hair is exactly his usual style, unchanged. The power shows instead in his eyes, which glow pure white, "
       "and in a tall column of white light and flame rising behind him, with debris lifting off the ground. Grim and determined.",
    33: "Draw the same man as in both reference images, Donald Trump, a man in his late seventies, with his own face clearly recognisable, "
       "still wearing his dark suit jacket, white shirt and tie (not a martial-arts outfit, not an anime hero's body). "
       "Draw him in the same ink style as the second reference image, raising his right fist high exactly as in the first reference photo. "
       "His hair is his usual style, slightly windswept, NOT spiky. The power shows as a towering wall of white energy behind him "
       "shaped like a huge wave about to break, with the stage cracking under his feet. He looks calm and unstoppable.",
    34: "Draw the same man as in both reference images, Donald Trump, a man in his late seventies, with his own face clearly recognisable, "
       "still wearing his dark suit jacket, white shirt and tie (not a martial-arts outfit, not an anime hero's body). "
       "Draw him in the same ink style as the second reference image, raising his right fist high exactly as in the first reference photo. "
       "His hair is his usual style, NOT spiky. Draw it as a classic shonen manga climax panel: an enormous radial burst of speed lines, "
       "a shockwave ring expanding from his raised fist, his suit jacket and tie flapping in the blast. Shouting.",
    41: "Draw the man in the reference photo, Donald Trump, recognisable, taking the presidential oath of office: right hand raised, "
        "left hand on a Bible, in a dark overcoat and suit. Behind him an enormous white aura of power rises into the sky like a tower of light, "
        "and the Capitol dome stands small in the background. He is calm and absolutely powerful, the most powerful man in the world.",
    42: "Draw the man in the reference photo, Donald Trump, recognisable, seated behind the Resolute Desk in the Oval Office, hands folded, "
        "perfectly calm. A vast, quiet white aura of power fills the room around him and pours out of the windows; the presidential seal "
        "on the carpet glows. He looks like the most powerful man in the world, at rest.",
    35: "Draw the man in the first reference photo, Donald Trump, recognisable, in the same moment as that photo: a close-up of his face and shoulders "
        "just after the shot. NO other people, NO hands or arms on him: he stands alone. His RIGHT EAR is clearly visible and clearly wounded and bloody: "
        "the ear itself is smeared with blood and thick streaks of blood run from the ear down his cheek and jaw "
        "(drawn in solid black ink, since the panel is monochrome; the bloody ear must be the most obvious detail). His hair is his own usual style, NOT spiky. "
        "His eyes glow pure white, exactly like the second reference image, and a column of white light rises behind him. Grim, unafraid, transformed. "
        "Draw it in the same ink style as the second reference image.",
}
level, ref, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
model = sys.argv[4] if len(sys.argv) > 4 else "gemini-3-pro-image"
refs = [ref] + ([os.environ["REF2"]] if os.environ.get("REF2") else [])
body = {"contents": [{"parts": [
    *[{"inline_data": {"mime_type": "image/png" if r.endswith(".png") else "image/jpeg", "data": base64.b64encode(open(r, "rb").read()).decode()}} for r in refs],
    {"text": LEVELS[level] + " " + STYLE}]}],
    "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "1:1"}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
try:
    d = json.load(urllib.request.urlopen(req, timeout=300))
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode()[:800]); sys.exit(1)
for c in d.get("candidates", []):
    for p in c.get("content", {}).get("parts", []):
        if "inlineData" in p or "inline_data" in p:
            blob = p.get("inlineData") or p.get("inline_data")
            open(out, "wb").write(base64.b64decode(blob["data"])); print("wrote", out); sys.exit(0)
        if "text" in p: print("text:", p["text"][:300])
print("no image:", json.dumps(d)[:800]); sys.exit(1)
