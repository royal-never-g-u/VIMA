"""
VIMA Figure Color System
========================
Central palette for all Experiment 2 figures.
Import this module instead of hard-coding hex values.

Design principles
-----------------
① Primary pair   : blue / burnt-sienna (colorblind-safe, Blue–Orange axis)
② Carbon sources : ColorBrewer Dark2 (4 of 8) — distinct from ①
③ Pathway bands  : very-low-saturation tints (ColorBrewer single-hue level-1)
④ MARE indicator : muted green / salmon (avoids traffic-light harshness)
⑤ ICL ON/OFF     : primary blue / neutral gray
⑥ Heatmap        : blue-anchored diverging (negative=blue, zero=white, positive=red)
"""

from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
import numpy as np

# ── ① Primary semantic pair ────────────────────────────────────────────────
MFA   = "#2166AC"   # 13C-MFA / measured reference
VIMA  = "#D6604D"   # VIMA simulation / predicted

# ── ② Carbon sources (ColorBrewer Dark2) ──────────────────────────────────
GLUCOSE  = "#1B9E77"
GLYCEROL = "#7570B3"
PYRUVATE = "#E7298A"
ACETATE  = "#66A61E"

CARBON_COLORS: dict[str, str] = {
    "glucose":  GLUCOSE,
    "glycerol": GLYCEROL,
    "pyruvate": PYRUVATE,
    "acetate":  ACETATE,
    # condition-id keys
    "Holms1996_Glucose":  GLUCOSE,
    "Holms1996_Glycerol": GLYCEROL,
    "Holms1996_Pyruvate": PYRUVATE,
    "Holms1996_Acetate":  ACETATE,
}

CARBON_ORDER = ["Glucose", "Glycerol", "Pyruvate", "Acetate"]
CARBON_LABELS = CARBON_ORDER

# ── ③ Pathway colors ───────────────────────────────────────────────────────
# Saturated label color (for text, sidebar bar, dot color in Cleveland)
PATHWAY_LABEL: dict[str, str] = {
    "Glycolysis":   "#2171B5",   # Blues-7
    "PPP":          "#238B45",   # Greens-7
    "TCA":          "#A63603",   # Oranges-7
    "Anaplerotic":  "#54278F",   # Purples-7
    "Glyoxylate":   "#993404",   # YlOrBr-7
    "Acetate act.": "#005A32",   # Greens-9
    "Other":        "#636363",   # Greys
    # aliases
    "anaplerotic":  "#54278F",
    "glyoxylate":   "#993404",
    "tca":          "#A63603",
    "glycolysis":   "#2171B5",
    "ppp":          "#238B45",
    "acetate":      "#005A32",
}

# Very-low-saturation band tints (for axhspan / background shading)
PATHWAY_BAND: dict[str, str] = {
    "Glycolysis":   "#EFF3FF",
    "PPP":          "#E5F5E0",
    "TCA":          "#FFF5EB",
    "Anaplerotic":  "#F2F0F7",
    "Glyoxylate":   "#FEE6CE",
    "Acetate act.": "#F0F9E8",
    "Other":        "#F7F7F7",
    # aliases
    "anaplerotic":  "#F2F0F7",
    "glyoxylate":   "#FEE6CE",
    "tca":          "#FFF5EB",
    "glycolysis":   "#EFF3FF",
    "ppp":          "#E5F5E0",
    "acetate":      "#F0F9E8",
}

# ── ④ MARE / error indicator ───────────────────────────────────────────────
GOOD    = "#74C476"   # MARE ≤ 30% threshold (muted green)
ELEVATED = "#FB6A4A"  # MARE > 30%  (salmon-red)

# Connecting-line colors in Cleveland plot
LINE_GOOD   = "#BDBDBD"   # |rel_err| ≤ 30 %  → light gray
LINE_MAGOFF = "#FD8D3C"   # sign ✓, magnitude off → muted orange
LINE_SIGN   = "#CB181D"   # sign wrong → dark red

# ── ⑤ ICL ON / OFF ────────────────────────────────────────────────────────
ICL_ON  = MFA         # "#2166AC" — consistent with measured-active state
ICL_OFF = "#BDBDBD"   # neutral gray

# Background shading for glyoxylate panel
ICL_BG_ON      = "#EFF3FF"   # very light blue — shunt active
ICL_BG_OFF     = "#F7F7F7"   # near-white gray — shunt silent
ICL_BG_MISMATCH = "#FFF5EB"  # very light amber — FBA false-positive

# ── ⑥ Diverging heatmap (flux) ────────────────────────────────────────────
# Negative flux → blue family (anchored to MFA blue)
# Zero          → white
# Positive flux → red family
_HEATMAP_NODES = [
    (0.00, "#2166AC"),   # deep blue  (max negative)
    (0.25, "#6BAED6"),   # mid blue
    (0.45, "#C6DBEF"),   # pale blue
    (0.50, "#FFFFFF"),   # zero
    (0.55, "#FCBBA1"),   # pale red
    (0.75, "#FC4E2A"),   # mid red
    (1.00, "#CB181D"),   # deep red   (max positive)
]

FLUX_CMAP: LinearSegmentedColormap = LinearSegmentedColormap.from_list(
    "vima_flux",
    [(t, c) for t, c in _HEATMAP_NODES],
)


# ── Convenience helpers ───────────────────────────────────────────────────
def pathway_label_color(pathway: str, fallback: str = "#636363") -> str:
    return PATHWAY_LABEL.get(pathway, PATHWAY_LABEL.get(pathway.lower(), fallback))


def pathway_band_color(pathway: str, fallback: str = "#F7F7F7") -> str:
    return PATHWAY_BAND.get(pathway, PATHWAY_BAND.get(pathway.lower(), fallback))


def carbon_color(condition: str, fallback: str = "#636363") -> str:
    key = condition.replace("Holms1996_", "").lower()
    return CARBON_COLORS.get(condition, CARBON_COLORS.get(key, fallback))


def register_cmap() -> None:
    """Register FLUX_CMAP with matplotlib so it can be used by name 'vima_flux'."""
    try:
        plt.colormaps.register(FLUX_CMAP, name="vima_flux", force=True)
    except AttributeError:
        # matplotlib < 3.5 fallback
        plt.register_cmap(name="vima_flux", cmap=FLUX_CMAP)
