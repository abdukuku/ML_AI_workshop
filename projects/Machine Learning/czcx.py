"""
funnel_diagram.py

Generates a proportional funnel diagram (TAM → SAM → SOM) using matplotlib.
Values are in millions by default; change `labels` and `values` to your own.
"""

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np

# ---------- INPUT: edit these ----------
labels = ["TAM\n7.9M", "SAM\n1.19M", "SOM\n0.24M"]
values = np.array([7.9, 1.19, 0.24])   # numeric values (same units as labels)
title = "Conservative Market Funnel — Disability-Focused Market (Germany)"
output_filename = "funnel_conservative.png"
dpi = 300
# ---------------------------------------

# Normalize widths to a convenient max width (for plotting)
max_width = 6.0   # horizontal width in plot units for the largest segment
norm_widths = (values / values.max()) * max_width

# Vertical layout
n = len(values)
height = 1.0                 # height of each funnel segment
gap = 0.12                   # vertical gap between segments
total_height = n * height + (n - 1) * gap

# Colors (you can customize)
colors = ["#d98400", "#f0a500", "#f6c85f"]  # from wide->narrow (can reverse)

fig, ax = plt.subplots(figsize=(6, 8))
ax.set_xlim(-max_width*0.55, max_width*1.05)
ax.set_ylim(0, total_height)
ax.axis('off')

# Draw segments as trapezoids from top (largest) to bottom (smallest)
y_top = total_height - height  # y position of top segment
for i in range(n):
    w_top = norm_widths[i] if i == 0 else norm_widths[i-1]  # previous width above
    w_bottom = norm_widths[i]
    # center horizontally at x = 0
    x_tleft = -w_top / 2
    x_tright = w_top / 2
    x_bleft = -w_bottom / 2
    x_bright = w_bottom / 2

    # coordinates for polygon (clockwise)
    coords = [
        (x_tleft, y_top + height),   # top-left
        (x_tright, y_top + height),  # top-right
        (x_bright, y_top),           # bottom-right
        (x_bleft, y_top),            # bottom-left
    ]
    poly = Polygon(coords, closed=True, facecolor=colors[i], edgecolor='k', linewidth=0.7)
    ax.add_patch(poly)

    # Text annotations: label on the left inside, numeric value on the right inside
    # compute center of the trapezoid
    cx = 0.0
    cy = y_top + height * 0.5
    # percentage relative to top (TAM)
    pct_of_tam = values[i] / values[0] * 100.0
    label_text = f"{labels[i]}"
    value_text = f"{values[i]:.2f}M\n({pct_of_tam:.1f}%)"
    ax.text(-max_width*0.48, cy, label_text, va='center', ha='left', fontsize=11, weight='bold')
    ax.text(max_width*0.48, cy, value_text, va='center', ha='right', fontsize=10)

    # move down for next segment
    y_top -= (height + gap)

# Title and footer
ax.set_title(title, fontsize=14, weight='bold', pad=16)
ax.text(0, -0.08 * total_height, "Source: conservative administrative definition (GdB ≥ 50).", 
        ha='center', va='top', fontsize=9, color='gray')

plt.tight_layout()
plt.savefig(output_filename, dpi=dpi, bbox_inches='tight')
print(f"Funnel diagram saved to: {output_filename}")
plt.show()
