#!/usr/bin/env python3
"""Draw a 1024x1024 PNG of a fridge at 3 a.m. with food's secret night life.

FLAT CARTOON, bold black 6px outlines, LARGE shapes, thumbnail readable.
Output: /output/entry.png — 1024x1024 PNG, <1MiB.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pilshim import Image, ImageDraw
import math

W, H = 1024, 1024
# Create canvas with dark blue-gray background
canvas = Image.new("RGB", (W, H), (30, 38, 54))
draw = ImageDraw.Draw(canvas)


# ---- helper: draw a filled rect with a 6px black outline ----
def out_rect(x1, y1, x2, y2, fill):
    """Draw a 6px black outline rectangle filled with <fill>."""
    # draw the outer border (6px wide) in black
    draw.rectangle([x1 - 6, y1 - 6, x2 + 6, y2 + 6], outline=(0, 0, 0, 255), width=6)
    # draw the inner fill
    draw.rectangle([x1, y1, x2, y2], fill=fill)


# ---- helper: draw a filled ellipse with a 6px black outline ----
def out_ellipse(x1, y1, x2, y2, fill):
    """Draw a 6px black outline ellipse filled with <fill>."""
    draw.ellipse([x1 - 6, y1 - 6, x2 + 6, y2 + 6], outline=(0, 0, 0, 255), width=6)
    draw.ellipse([x1, y1, x2, y2], fill=fill)


# ---- helper: draw text-free (no letters anywhere) ----
# We explicitly avoid any glyph rendering.


# ============================================================
# 1. Background: fridge interior wall (30,38,54) already set
# ============================================================
# canvas already has (30,38,54)


# ============================================================
# 2. Interior frame: walls left x<110 and right x>914 filled (22,28,42)
# ============================================================
out_rect(0, 0, 109, 1023, (22, 28, 42, 255))  # left wall
out_rect(914, 0, 1023, 1023, (22, 28, 42, 255))  # right wall


# ============================================================
# 3. 3 shelf boards height 26px at y=250, y=500, y=750,
#    spanning x=100..924, color (55,65,88)
# ============================================================
for shelf_y in [250, 500, 750]:
    out_rect(100, shelf_y, 924, shelf_y + 26, (55, 65, 88, 255))


# ============================================================
# 4. Bulb: soft warm halo — many concentric circles
#    alpha-decreasing from warm yellow (255,214,120) at center (512,120)
#    radius ~170 to fully transparent; nothing dark.
# ============================================================
bulb_cx, bulb_cy = 512, 120
bulb_r = 170

# Draw concentric circles with alpha decreasing from center to edge
# Use 20 circle layers for smooth gradient
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gdraw = ImageDraw.Draw(glow)
for i in range(28, 0, -1):
    t = i / 28  # 1 at outer edge, small at core
    a = int(200 * (1 - t) ** 2)
    rr = int(bulb_r * t)
    gdraw.ellipse([bulb_cx - rr, bulb_cy - rr, bulb_cx + rr, bulb_cy + rr],
                  fill=(255, 214, 120, a))
canvas = Image.alpha_composite(canvas.convert("RGBA"), glow).convert("RGB")
draw = ImageDraw.Draw(canvas)

# Small bulb shape at (512,70) — a circle diameter ~40px
out_ellipse(512 - 20, 70 - 20, 512 + 20, 70 + 20, (255, 214, 120, 255))


# ============================================================
# 5. Clock: round wall clock face radius 60 at (185,150)
#    white face, black rim, hands at exactly 3:00, tiny dark tick marks.
#    NO text anywhere.
# ============================================================
# Clock: radius 45, pale warm white face
out_ellipse(185 - 45, 150 - 45, 185 + 45, 150 + 45, (235, 230, 215, 255))
# Black rim — 6px outline (out_ellipse draws this)

# Tick marks — 6px long, 6px inward from rim, color black
tick_data = [
    # 12 o'clock
    (185, 150 - 39, 150 - 45),
    # 1 o'clock
    (215, 150 - 39, 150 - 45),
    # 2 o'clock
    (237, 150 - 39, 150 - 45),
    # 3 o'clock — vertical tick at rim, pointing downward
    (230, 150 - 45, 150 - 39),
    # 4 o'clock
    (237, 150 + 39, 150 + 45),
    # 5 o'clock
    (215, 150 + 39, 150 + 45),
    # 6 o'clock
    (185, 150 + 39, 150 + 45),
    # 7 o'clock
    (155, 150 + 39, 150 + 45),
    # 8 o'clock
    (143, 150 + 39, 150 + 45),
    # 9 o'clock — vertical tick at rim, pointing downward
    (140, 150 - 39, 150 - 45),
    # 10 o'clock
    (215, 150 - 39, 150 - 45),
    # 11 o'clock
    (185, 150 - 39, 150 - 45),
]

for x, y1, y2 in tick_data:
    draw.line([x, y1, x, y2], fill=(0, 0, 0, 255), width=2)


# Clock hands at exactly 3:00
# At 3:00: minute hand points to 12 (up), hour hand points to 3 (right)
# In image coords: up = decrease y, right = increase x
# Hands scaled for radius 45 (was 60)

# Minute hand (pointing to 12, length = radius 45)
draw.line([185, 150, 185, 105], fill=(0, 0, 0, 255), width=3)
# Hour hand (pointing to 3, length = radius 45)
draw.line([185, 150, 230, 150], fill=(0, 0, 0, 255), width=3)


# ============================================================
# 6. TOP SHELF (y 150-250): MILK CARTON at x=380-500
#    — cream body with roof-top fold
#    — big narrowed eye pair (sleepy guard)
#    — flashlight: yellow cone polygon from carton (500,200) widening to (760,260)
#    — small green pickle lying flat "caught" in the beam at (680,225)
# ============================================================

# Milk carton main body: x=380-500, y=190-250 (sitting on shelf base at y=250... wait, shelf is at y=250
# but top shelf area is y=150-250. Let me position carton inside top shelf.)
# Position carton: sitting on the shelf, from y=190 to y=250 (60px tall, sitting on y=250 shelf board)
# But shelf board is at y=250 with height 26px. The top shelf area is y=150-250.
# Let me position the carton so it sits on the shelf board.
# Shelf board goes from y=250 to y=276 (26px tall). The carton sits on top of that
# or within the shelf area. Let me just position it at y=190-250 so it's within the top shelf area.

# Actually, re-reading spec: "TOP SHELF (y 150-250)" and "MILK CARTON standing guard at x=380-500".
# The carton should be within y=150-250. Let me put it from y=190 to y=250 (sitting on the shelf base).

out_rect(380, 190, 500, 250, (240, 225, 190, 255))  # cream body

# Roof-top fold — a lighter rectangle under the top edge
draw.rectangle([380, 190 - 10, 500, 190], fill=(255, 245, 230, 255))

# Big sleepy eyes — white ellipses with black pupils, half-closed lids
for ex in (393, 435):
    draw.ellipse([ex, 206, ex + 24, 228], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
    draw.ellipse([ex + 8, 216, ex + 16, 226], fill=(0, 0, 0, 255))
    draw.rectangle([ex - 2, 206, ex + 26, 213], fill=(240, 225, 190, 255))  # half-closed lid

# Flashlight: yellow cone polygon from carton right edge (500,200) widening to (760,260)
flashlight_pts = [
    (500, 200),
    (760, 260),
    (760, 250),
    (500, 240),
]
# Draw the flashlight cone with 6px black outline first, then yellow fill
# Outline
draw.polygon(flashlight_pts, outline=(0, 0, 0, 255), width=6)
# Fill — but need to be careful: the polygon outline already drawn, now fill
# Let me redraw: first fill, then outline on top
draw.polygon(flashlight_pts, fill=(255, 235, 150, 255))

# Small green pickle "caught" in the beam at (680,225)
# Pickle: green ellipse, lying flat
draw.ellipse([670, 220, 690, 235], fill=(90, 160, 60, 255))
# Tiny eye on pickle
draw.ellipse([675, 222, 678, 225], fill=(0, 0, 0, 255))


# ============================================================
# 7. MIDDLE SHELF (y 300-500): three tupperware containers as a meeting
# ============================================================

# Container A (lead, presenting) x=170-390 y=330-480
# Orange body (240,140,60)
out_rect(170, 330, 390, 480, (240, 140, 60, 255))

# Lid ajar tilted open like a raised hand (polygon on top)
# Lid sits on top of container at y=330
# Tilted polygon: left-up, right-up
draw.polygon([
    (170, 330),           # left edge
    (150, 310),           # tilted up/left
    (390 + 15, 310),      # tilted up/right
    (390, 330),           # right edge
], fill=(240, 140, 60, 255))  # same orange

# Two wide eyes looking at others
# Left eye socket area
draw.rectangle([200, 350, 215, 370], outline=(0, 0, 0, 255), width=2)
# Right eye socket area
draw.rectangle([265, 350, 280, 370], outline=(0, 0, 0, 255), width=2)
# Pupils looking at each other
draw.ellipse([203, 355, 212, 362], fill=(0, 0, 0, 255))  # left pupil
draw.ellipse([268, 355, 277, 362], fill=(0, 0, 0, 255))  # right pupil

# Open mouth talking — arc
draw.arc([230, 380, 260, 395], start=0, end=180, fill=(0, 0, 0, 255), width=3)


# Container B x=430-610 y=350-480 teal body (60,170,160)
out_rect(430, 350, 610, 480, (60, 170, 160, 255))

# Sleepy half-closed eyelids
# Left eye — half closed, with upper lid darker
draw.rectangle([455, 360, 475, 390], outline=(0, 0, 0, 255), width=2)
# Upper lid shadow
draw.polygon([(455, 360), (460, 365), (475, 365), (470, 360)], fill=(60, 170, 160, 255))
# Pupil partially covered
draw.ellipse([460, 365, 470, 375], fill=(0, 0, 0, 255))

# Right eye — half closed
draw.rectangle([505, 360, 525, 385], outline=(0, 0, 0, 255), width=2)
draw.polygon([(505, 360), (510, 365), (525, 365), (520, 360)], fill=(60, 170, 160, 255))
draw.ellipse([510, 370, 520, 380], fill=(0, 0, 0, 255))

# Neutral mouth
draw.arc([510, 400, 550, 415], start=0, end=180, fill=(0, 0, 0, 255), width=2)


# Container C x=650-850 y=350-480 red body (210,80,70)
out_rect(650, 350, 850, 480, (210, 80, 70, 255))

# Red lid slightly ajar tilted 15deg matching body color, outlined black
# Lid sits on top of container at y=330, spans width of container with tilt
draw.polygon([
    (650, 350),                    # left bottom
    (630, 340),                    # tilted up/left
    (850 + 15, 340),               # tilted up/right (extend slightly beyond)
    (850, 350),                    # right bottom
], fill=(210, 80, 70, 255))       # same red body color
# Draw black outline on the lid polygon
# Redraw with outline - since polygon was filled, let's draw an outline polygon
# Actually, let's just draw a black rectangle outline at the tilted position
# We need to redraw - first draw a black polygon on top with width=3
draw.polygon([
    (650, 350),                    # left bottom
    (630, 340),                    # tilted up/left
    (850 + 15, 340),               # tilted up/right
    (850, 350),                    # right bottom
], outline=(0, 0, 0, 255), width=3)  # black outline

# Raised eyebrow above container C — black angled rectangle
draw.rectangle([665, 335, 735, 350], outline=(0, 0, 0, 255), width=3)

# (cards moved to the pickle poker game on the bottom shelf)

# Jam jar between B and C facing the lead like an audience member
# Between containers B (430-610) and C (650-850), so roughly x=610-650
# y=350-480 (middle shelf area)
# Jam jar: cream jar body, red jam, brown lid
draw.ellipse([598, 370, 645, 432], fill=(240, 225, 190, 255), outline=(0, 0, 0, 255), width=4)
draw.ellipse([610, 388, 633, 420], fill=(200, 50, 50, 255))
draw.rectangle([605, 358, 638, 372], fill=(210, 165, 135, 255), outline=(0, 0, 0, 255), width=3)
# two tiny eyes on the jar (audience member)
draw.ellipse([611, 376, 619, 384], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
draw.ellipse([625, 376, 633, 384], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
draw.ellipse([614, 379, 617, 382], fill=(0, 0, 0, 255))
draw.ellipse([628, 379, 631, 382], fill=(0, 0, 0, 255))


# ============================================================
# 8. BOTTOM SHELF (y 550-750): CAKE at x=200-480
#    — pink-frosted cake with one big bite missing on its right edge
#    — crumb dots under the bite
#    — two eyes fully on pink frosting (white ellipse + black pupil)
#    — 3 small music-note glyphs above its head
# ============================================================

# Cake: x=200-480, y=550-700 (within bottom shelf y=550-750)
# Pink-frosted cake with cream underneath

# First, draw the cake base (cream: 240,225,190)
out_rect(200, 550, 480, 700, (240, 225, 190, 255))

# Frosting on top — pink (255,184,222), height 30px
out_rect(205, 550, 475, 580, (255, 184, 222, 255))

# Big bite missing on the right edge — rounded bite arc
# Bite: pieslice from the right edge, curved inward
bite_center_x = 480
bite_center_y = 625  # vertical center of frosting height
bite_radius = 30
# Draw the bite as a pieslice of the cream color (erasing it)
# Starting angle: -30 degrees (pointing right-down), ending at 30 degrees (pointing right-up)
# This creates a curved bite arc on the right edge
from math import pi
bite_start_angle = -pi / 6  # -30 degrees
bite_end_angle = pi / 6     # +30 degrees
# Draw the bite area using pieslice-like erasure:
# Draw a filled sector by drawing two radii and filling
# Actually, Pillow doesn't have pieslice, so let me simulate it:
# Draw a rectangle that approximates, then use ellipse for the curved part
# Better approach: draw the bite as an ellipse indentation from the right edge
bite_center_x = 480
bite_center_y = 625  # vertical center of frosting height
bite_radius = 30
# Rounded bite taken out of the RIGHT edge: erase with background-colored
# circle centered exactly on the edge, then trace its inner arc in black.
draw.ellipse([455, 590, 505, 660], fill=(30, 38, 54, 255))
draw.arc([455, 590, 505, 660], start=90, end=270, fill=(0, 0, 0, 255), width=6)
# Crumb dots under the bite
for cx, cy in [(462, 672), (474, 678), (466, 684), (480, 683), (458, 690)]:
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(240, 225, 190, 255))

# Two eyes fully on pink frosting area, white ellipse + black pupil
# Eyes positioned near the top of the cake, on the pink frosting
# Left eye
draw.ellipse([230, 575, 250, 595], outline=(0, 0, 0, 255), width=2)  # white sclera area
draw.ellipse([235, 580, 245, 590], fill=(255, 255, 255, 255))  # white iris
draw.ellipse([238, 582, 242, 588], fill=(0, 0, 0, 255))  # black pupil — centered in white
# Right eye
draw.ellipse([270, 575, 290, 595], outline=(0, 0, 0, 255), width=2)  # white sclera area
draw.ellipse([275, 580, 285, 590], fill=(255, 255, 255, 255))  # white iris
draw.ellipse([278, 582, 282, 588], fill=(0, 0, 0, 255))  # black pupil — centered in white

# 3 small music-note glyphs floating above its head
# Position: above the eyes, y around 560, x between the eyes or above
music_note_positions = [
    (280, 525),  # left note
    (310, 520),  # middle note  
    (340, 525),  # right note
]
for i, (nx, ny) in enumerate(music_note_positions):
    # Music note: circle head + stem with flag
    # Head: small filled ellipse
    draw.ellipse([nx - 5, ny - 5, nx + 5, ny + 5], fill=(0, 0, 0, 255))
    # Stem: vertical line downwards
    draw.line([nx, ny + 5, nx, ny - 15], fill=(0, 0, 0, 255), width=2)
    # Flag / beam — eighth note
    draw.line([nx - 4, ny - 15, nx - 9, ny - 22], fill=(0, 0, 0, 255), width=2)
    draw.line([nx + 4, ny - 15, nx + 9, ny - 22], fill=(0, 0, 0, 255), width=2)


# ============================================================
# 9. Pickles poker game bottom-right x=640-900 y=560-720
#    — a wide glass jar outline
#    — 3 green pickle silhouettes with eyes leaning over
#    — 5 small white card rectangles on the shelf
# ============================================================

# Wide glass jar outline at bottom-right
# Jar: wide ellipse spanning x=640-900, y=560-720 (outline drawn below in the poker block)
# Actually out_ellipse fills with the given color. I need just the outline.
# Let me draw a black ellipse first as the jar outline, then the pickles inside
# Draw a black ellipse with width=6 for the jar outline
# Pillow doesn't support "outline only" easily, so let me draw a black ellipse 
# that's slightly larger, then the green pickles on top.

# Actually, let me reconsider. The spec says "a wide glass jar outline". 
# Let me draw the jar as a black-outlined ellipse with no fill,
# then draw pickles inside.

# Draw jar outline: black ellipse width=6, but since out_ellipse fills,
# I'll draw a larger black ellipse then a smaller... no, that's wrong.

# Let me just draw the jar as an black ellipse (filled with dark color) 
# and the pickles on top. Or better: draw the jar outline using the 
# rectangle/ellipse outline approach.

# Draw jar body — black ellipse serving as outline
# I'll draw it by first drawing a white/background ellipse, then a black outline on top
# Actually, simplest: draw the jar as a black ellipse (no fill color specified means... 
# in Pillow, ellipse always needs a fill color). Let me use out_ellipse with 
# transparent... no. Let me just fill the jar with a very dark color 
# and the pickles will be on top.

# Wide glass jar: outline only, pickles + card game inside
draw.ellipse([640, 560, 900, 720], outline=(0, 0, 0, 255), width=6)
draw.rectangle([700, 545, 840, 565], fill=(120, 130, 155, 255), outline=(0, 0, 0, 255), width=5)  # jar lid

# 3 green pickle silhouettes leaning over the cards, each with two eyes
for px in (672, 742, 812):
    draw.rounded_rectangle([px, 590, px + 34, 680], radius=16, fill=(90, 160, 60, 255),
                           outline=(0, 0, 0, 255), width=4)
    draw.ellipse([px + 6, 604, px + 15, 613], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=1)
    draw.ellipse([px + 19, 604, px + 28, 613], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=1)
    draw.ellipse([px + 9, 607, px + 13, 611], fill=(0, 0, 0, 255))
    draw.ellipse([px + 22, 607, px + 26, 611], fill=(0, 0, 0, 255))

# 5 small white cards on the shelf between the pickles
card_y = 690
for cx in (662, 702, 742, 782, 822):
    draw.rectangle([cx, card_y, cx + 24, card_y + 14], fill=(255, 255, 255, 255),
                   outline=(0, 0, 0, 255), width=3)


# ============================================================
# 10. Ensure ALL food items have 4px dark outlines
# ============================================================
# The out_rect and out_ellipse helpers already add 6px black outlines.
# However, some elements used direct draw.rectangle/draw.ellipse with 
# outline parameters. Let me verify and ensure consistency.
# 
# Key elements that need 4px/6px black outlines:
# - Shelf boards (already via out_rect with 6px)
# - Clock face (already via out_ellipse with 6px)
# - Milk carton (already via out_rect with 6px)
# - Containers A, B, C (already via out_rect with 6px)
# - Cake (already via out_rect with 6px)
# - Pickles and jar (drawn directly, need outlines added)
# - Cards (drawn directly, need outlines)

# Let me add outlines to the pickle and card elements that were drawn directly:

# (outline pass no longer needed — pickles and cards draw with outlines)

# Add outline to jar area - draw a black ellipse border
# Jar outline: wide ellipse at x=640-900, y=560-720 with 6px width
# Since Pillow ellipse always fills, let me draw a black rectangle border instead
# to frame the jar area. Actually, let me just ensure the dark background 
# shows through and the pickles have their outlines.

# The jar area already has the dark background (30,38,54) and pickles on top.
# The pickles now have 4px black outlines added above.

# ============================================================
# Final: save the image
# ============================================================
import os
os.makedirs("/output", exist_ok=True)
canvas.save("/output/entry.png", format="PNG", optimize=True)
print("Saved /output/entry.png - 1024x1024 PNG")