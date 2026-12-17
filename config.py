"""Constants, color theme, and page list for TemuKampus."""
FMT = "%Y-%m-%d %H:%M"
CATEGORIES = ["ID Card", "Electronics", "Wallet/Bag", "Keys", "Other"]
BUILDINGS = ["Campus Library (UPT)", "Canteen", "Building A", "Building B", "Laboratory", "Other"]
# Map layout: a 3 x 2 grid of tiles, one per BUILDINGS entry, so report counts always match the form.
MAP = {name: (40 + (i % 3) * 190, 45 + (i // 3) * 150, 180, 100) for i, name in enumerate(BUILDINGS)}

# Semantic palette: every widget draws from these theme roles.
THEME = {
    "background": "#0E1124", "surface": "#161B36", "surface_alt": "#1D2446", "sidebar": "#0A0C1B",
    "foreground": "#F4F6FF", "muted": "#8E99C2", "border": "#2B3461", "field": "#1A2142",
    "primary": "#7B5CFF", "primary_hover": "#9479FF", "primary_ink": "#FFFFFF",
    "mint": "#34E0B4", "coral": "#FF8A6B", "gold": "#FFD166", "lilac": "#A99BFF",
    "selected": "#262F5E",
}
T = THEME
BG, INK, ACCENT = T["background"], T["foreground"], T["primary"]
TYPE_COLOR = {"lost": T["coral"], "found": T["mint"]}
# Refilled when the app starts (see theme.py -> pick_fonts)
FONT = "Segoe UI"
MONO = "Consolas"

PAGES = {
    "home": ("Overview", "Your campus lost & found at a glance"),
    "report": ("New report", "Tell us what you lost or found"),
    "list": ("All items", "Browse reports and claim what is yours"),
    "map": ("Campus map", "See where reports are concentrated"),
    "notifications": ("Notifications", "Possible matches and updates"),
}
