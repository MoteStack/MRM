# Active MRM appearance profile: soft grey frost.
# Edit this file to restyle MRM, then rebuild the installer. Renderers keep
# scene placement, wrapping, scrolling and interaction. Most kit dimensions
# are at 1080 lines; Choices, Check ahead and Story line use 800 x 600.
# Colours can include alpha. Text roles and palettes that appear on different
# grounds have their own entries so each can keep its contrast.
#
# Roboto and the icon fonts are shipped under their licences in fonts/.
# Windows-native fonts are loaded from the player's system when available.

init 999 python:

    # Shared palette and component accents.
    URMK_COLOURS = python_dict((
        ("glass", "#dcdfe596"),         # translucent window only
        ("glass-rim", "#ffffffa6"),
        ("surface", "#e6ebf0"),         # opaque supporting surfaces
        ("surface-tint", "#ffffff32"),
        ("surface-2", "#d1d9e2"),
        ("track", "#24384a38"),
        ("thumb", "#344b68a6"),
        ("thumb-hover", "#263e59"),
        ("badge-rim", "#0f1013"),
        ("badge-muted", "#2a2d33"),
        ("badge-muted-ink", "#8a909a"),
        ("ink", "#0d1724"),
        ("ink-muted", "#141b25"),
        ("ink-faint", "#181b27"),
        ("line", "#23375055"),
        ("graph-line", "#415469"),
        ("accent", "#7ab0ff"),
        ("accent-ink", "#07172e"),
        ("overview-accent", "#3979bb"),
        ("on-accent", "#0b1a30"),
        ("on-tone", "#16181d"),
        ("gain-accent", "#8be6ad"),
        ("warn-accent", "#f6cd72"),
        ("disabled", "#303944"),
        ("scrim", "#0000008c"),
        # A tone drawn directly on glass needs darker ink than its chip.
        ("gain-on-glass", "#081b14"), ("warn-on-glass", "#221801"),
        ("loss-on-glass", "#2a1214"), ("set-on-glass", "#210e30"),
        ("frozen-on-glass", "#071a2c"), ("watch-on-glass", "#20102d"),
        ("gain-bg", "#bbefd7"), ("gain-ink", "#0a3a2b"),
        ("warn-bg", "#f8e6b6"), ("warn-ink", "#4b3204"),
        ("loss-bg", "#f7d4d1"), ("loss-ink", "#6c1f24"),
        ("set-bg", "#e5cfff"),  ("set-ink", "#32114e"),
        ("frozen-bg", "#cee6fa"), ("frozen-ink", "#153f64"),
        ("frozen-edge", "#33688d"), ("frozen-tint", "#489cdf24"),
        ("frozen-value", "#153f64"), ("frozen-on", "#ffffff"), ("frozen-line", "#416480"),
        ("watch-bg", "#e8def9"), ("watch-ink", "#44276c"),
        ("watch-edge", "#704a99"), ("watch-tint", "#9464c91b"),
        ("ignored-bg", "#d7dce2"), ("ignored-ink", "#303a45"),
        ("ignored-edge", "#616b77"), ("ignored-tint", "#65748815"), ("ignored-dim", "#181b27"),
        ("ignored-button", "#303a45"),
        ("row-on", "#c7d6e7"),
        ("plain-bg", "#dce5ee"), ("plain-ink", "#172638"),
        ("hover", "#ffffff48"),
        ("accent-hover", "#ffffff14"),
        ("divider", "#253b5340"),
        ("quick-pins-shown", "#24465b"),
        ("quick-pins-hidden", "#465b68"),
        ("quick-pins-ink", "#ffffff"),

        ("window-shadow", "#0000008c"),
        ("notice-shadow", "#0000008c"),
        ("drag-grip", "#000"),
        ("transparent", "#0000"),
        ("notice-link-hover", "#095b8b"),
        ("notice-restore-ink", "#19364a"),
        ("notice-restore-fill", "#eef2f5"),
        ("notice-row-hover", "#c7e8d6"),
        ("story-link-hover", "#095B8B"),
        ("story-card-rim", "#96A8AA"),
        ("story-card-fill", "#EEF2EF"),
        ("story-forecast-rim", "#247657"),
        ("story-legend-rim", "#F3F7F7"),
        ("story-legend-fill", "#E5EDED"),
        ("story-overview-rim", "#F4F8F8"),
        ("story-overview-fill", "#E5EDED"),
        ("story-overview-position", "#185499"),
        ("story-scroll-track", "#82949C"),
        ("story-scroll-thumb", "#D7E2E4"),
        ("story-back-rim", "#566E7E"),
        ("story-back-fill", "#F6F6EF"),
        ("story-close-rim", "#E9F0F1"),
        ("story-close-fill", "#D5DFE1"),
        ("story-close-ink", "#152F3A"),
        ("story-close-hover", "#095B8B"),
        ("story-icon", "#006953"),
        ("search-key-selected", "#0b1a3033"),
        ("save-card-current", "#7ab0ff1a"),
        ("save-tile-current", "#7ab0ff1f"),
        ("save-drag-fill", "#0b1a308c"),
    ))

    # ---- sizes, at 1080 lines
    # text: name -> (size, line height); l and xl are bold
    URMK_TEXT = python_dict((("s", (16, 24)), ("m", (20, 32)), ("l", (28, 40)), ("xl", (48, 56))))
    URMK_TEXT_WEIGHTS = {"s": "regular", "m": "regular", "l": "bold", "xl": "bold"}
    URMK_ICON = 24
    URMK_QUICK_PIN_ICONS = (u"\ue0c7", u"\ue0c8")  # hidden, shown
    URMK_QUICK_PIN_BADGE = 28
    URMK_GAPS = {"tight": 4, "inline": 8, "row": 16, "column": 24}
    URMK_RADIUS = 14
    URMK_WINDOW_PAD = (32, 24)
    URMK_CHIP = (32, 16)                # height, words' padding at each side
    # button: kind -> (height, words' padding, text size)
    URMK_BUTTON_SIZE = python_dict((("big", (48, 24, "m")), ("small", (40, 16, "s"))))
    URMK_SWITCH = (48, 28, 20, 4)       # width, height, knob, the knob's gap to the edge
    URMK_CHOICES = (40, 4, 32, 16)      # height, inset, a choice's height, its words' padding
    URMK_ROW = (48, 16, 10)             # a menu row: height, padding at the sides, pointed-at radius
    # a ground: kind -> (colour, edge light, shadow (down, blur) or None)
    URMK_GROUNDS = python_dict((
        ("window", ("glass", True, (16, 48))),
        ("card", ("glass", True, (4, 16))),
        ("bubble", ("glass", True, (8, 24))),
        ("inset", ("glass", True, None)),
        ("main", ("accent", False, None)),
        ("warn", ("warn-accent", False, None)),        # the main button, yellow: wait
        ("gain", ("gain-accent", False, None)),        # the main button, green: done
        ("plain", ("surface-2", True, None)),
        ("quiet", (None, False, None)),
    ))
    # a button's words: kind -> colour, colour when pointed at or focused
    URMK_BUTTON_INK = python_dict((
        ("main", ("on-accent", "on-accent")),
        ("warn", ("on-tone", "on-tone")),
        ("gain", ("on-tone", "on-tone")),
        ("plain", ("ink", "ink")),
        ("quiet", ("ink-muted", "ink")),
    ))
    # the three weights of the drawings (400, 500, 700), as their own files
    URMK_FONTS = python_dict((("regular", "urmplus/fonts/Roboto-Regular.ttf"),
                              ("medium", "urmplus/fonts/Roboto-Medium.ttf"),
                              ("bold", "urmplus/fonts/Roboto-Bold.ttf")))
    URMK_ICON_FONT = "urmplus/fonts/MaterialIconsOutlined-Regular.otf"
    URMK_ICON_FONT_SOLID = "urmplus/fonts/MaterialIcons-Regular.ttf"   # the older displays
    # Roboto's ascent, descent and capital height per point of size. The
    # engine makes a line the ascent and the descent, each rounded up; the
    # kit pads it to its line height so that capitals sit in the middle of
    # it (UX: centred by the ink), measured by tests/check_kit.py.
    URMK_FONT_METRICS = (1900 / 2048.0, 500 / 2048.0, 1456 / 2048.0)


    # Stroke width, in kit pixels.
    URMK_EDGES = {"rim": 1, "tone-band": 3, "card-band": 4, "card-dash": 8}

    _URMN_HOST_FONT_FILES = (
        ("regular", "segoeui.ttf"),
        ("bold", "segoeuib.ttf"),
    )
    _URMN_HOST_FONT_ROOT = "urmplus/fonts/native-corner/"

    # Choices and Check ahead, in their 800 x 600 reference space.
    # Each text role gives ink, optional fill, size and whether it uses bold.
    URMK_NOTICE_TEXT = {
        "header": ("#162d37", None, 17, True),
        "heading": ("#162d37", None, 16, True),
        "body": ("#162d37", None, 15, False),
        "hidden": ("#53626a", None, 13, True),
        "tool": ("#065970", None, 12, True),
        "variable": ("#065970", None, 15, False),
        "current": ("#344696", None, 15, False),
        "arrow": ("#475963", None, 15, False),
        "inactive": ("#53626a", None, 15, False),
        "empty": ("#53626a", None, 12, False),
        "gain": ("#005b43", "#bce8d1", 15, False),
        "loss": ("#942e43", "#f6b8c4", 15, False),
        "set": ("#643385", "#e8d5f2", 15, False),
        "rule": ("#784907", None, 15, False),
        "operator": ("#784907", None, 13, True),
        "met": ("#005b43", "#b5e2cc", 13, True),
        "unmet": ("#942e43", "#f6b8c4", 13, True),
        "next": ("#005b43", "#c7e8d6", 11, True),
        "lines": ("#144f82", "#d5e8f8", 12, True),
        "jump": ("#854320", None, 15, True),
        "replay": ("#243e91", None, 15, False),
        "destination": ("#243e91", None, 15, False),
        "note": ("#475963", None, 14, False),
        "chevron": ("#475963", None, 16, True),
    }
    URMK_NOTICE_LEGEND_TEXT = (11, True)
    URMK_NOTICE_DIVIDER = "#a9b8be"
    URMK_NOTICE_SHELL = {
        "radius": 13, "restore-radius": 4, "restore-stroke": 1, "rim": 1,
        "shadow-down": 3, "shadow-right": 1, "shadow-blur": 3,
        "rim-light": .6, "upper-light": .4,
    }

    # Story line tracks (ink, width), markers (ink, radius) and text roles
    # (ink, optional fill, size, bold).
    URMK_STORY_TRACKS = {
        "taken": ("#006953", 3), "ahead": ("#486375", 2),
        "unknown": ("#536168", 2), "gap": ("#96A8AA", 1),
    }
    URMK_STORY_MARKS = {
        "check": (("#774705", 8),),
        "here": (("#185499", 11), ("#EDF6FF", 9), ("#185499", 5)),
        "unknown": (("#536168", 5), ("#EEF2EF", 3)),
        "focus": (("#805412", 15),),
        "entry": (("#006953", 5),),
        "end": (("#486375", 4),),
    }
    URMK_STORY_TEXT = {
        "header": ("#152F3A", None, 21, True),
        "context": ("#415861", None, 14, True),
        "visit": ("#185499", None, 14, True),
        "title": ("#152F3A", None, 17, True),
        "body": ("#152F3A", None, 15, False),
        "note": ("#415861", None, 14, False),
        "ordinal": ("#415861", None, 13, True),
        "label": ("#152F3A", None, 14, True),
        "operator": ("#774705", None, 14, True),
        "rule": ("#774705", None, 15, True),
        "variable": ("#075971", None, 15, True),
        "current": ("#39458B", None, 15, False),
        "arrow": ("#415861", None, 14, True),
        "target": ("#144F82", None, 15, True),
        "met": ("#075B40", "#B5E2CC", 13, True),
        "unmet": ("#932F42", "#F5C0C9", 13, True),
        "loss": ("#932F42", "#F5C0C9", 14, True),
        "gain": ("#075B40", "#B5E2CC", 14, True),
        "set": ("#623486", "#E8D7F2", 14, True),
        "hidden": ("#536168", "#DCE2E2", 13, True),
        "lines": ("#144F82", "#D5E8F8", 12, True),
        "lines-key": ("#144F82", "#D5E8F8", 11, True),
        "key": ("#152F3A", None, 12, True),
        "key-variable": ("#075971", None, 12, True),
        "key-current": ("#39458B", None, 12, True),
        "key-forecast": ("#075B40", None, 12, True),
    }
    URMK_STORY_RADII = {
        "card": 9, "chip": 5, "line-chip": 3,
        "legend-outer": 6, "legend-inner": 5,
        "legend-card-outer": 2, "legend-card-inner": 1,
        "legend-forecast-outer": 3, "legend-forecast-inner": 2,
        "overview-outer": 5, "overview-inner": 5, "scrollbar": 2,
        "back-outer": 7, "back-inner": 6, "close-outer": 6, "close-inner": 5,
    }
    URMK_STORY_STROKES = {
        "dash-step": 10, "dash-length": 6, "focus": 2,
        "card": 1, "forecast-card": 3, "arrow": 1, "icon": 2,
        "overview": 1, "overview-position": 1,
    }

    # The code's colours, on its opaque ground: one per kind of word, softened
    # for our panels (the user's 3a). None of them is a tone: they say what a
    # word is, never good or bad.
    URMK_CODE_COLOURS = python_dict((
        ("ground", "#edf0f4"),
        ("keyword", "#881c4d"),    # a statement or Python keyword, $
        ("string", "#843c22"),
        ("name", "#163f7a"),       # a name: a value, a speaker, an image
        ("call", "#6c4700"),       # a label jumped to, a function called
        ("number", "#275724"),     # a number, True, False, None
        ("op", "#303a46"),         # the signs between words
        ("comment", "#425661"),
        ("gutter", "#4f5863"),     # the line numbers
        ("mark", "#c5dcff"),       # a marked line's ground
        ("bar", "#24384a38"),      # a scrollbar's track
        ("thumb", "#344b68a6"),    # and its thumb
    ))
    URMK_CODE_FONT = "urmplus/fonts/RobotoMono.ttf"
    URMK_CODE_SIZE = (16, 28)      # the code's words and line, at 1080 lines
    URMK_CODE_WIDTH = 860          # the panel, at 1080 lines
    URMK_CODE_SHAPE = {
        "line-spacing-adjustment": 5, "marked-edge": 3, "note-radius": 3,
        "ground-radius": 10, "scrollbar-radius": 3, "scrollbar-width": 6,
    }

    # The page's own grounds, all from the kit's colours: (colour, radius
    # at 1080 lines).
    URMK_SEARCH_GROUNDS = python_dict((
        ("pill", ("surface-2", 20)), ("pill-on", ("accent", 20)),
        ("key", ("plain-bg", 8)), ("key-on", ("search-key-selected", 8)),
        ("value", ("surface-2", 8)),
        ("field-on", ("accent", 14)), ("field", ("surface", 12)),
    ))

    # Search hover RGB, blend fraction, minimum resulting alpha (0–255).
    URMK_SEARCH_HOVER = ((255, 255, 255), .08, 40)
    URMK_SEARCH_SHAPE = {"row-hover": 8, "frozen": 8, "switch": 20, "switch-stroke": 1, "row-selected": 10}
    URMK_SAVE_RADII = {"card": 14, "tile": 14, "drag": 8, "name": 8, "pill": 20,
                       "field": 10, "control": 16, "row-hover": 10}
    URMK_SHEET_LADDER = (40, 52, 8, 12)  # knob, marked step, gap per empty stop, full range limit
    URMK_SHEET_RADII = {"icon-hover": 20, "button": 14, "face": 12, "meter": 2, "rung-hover": 10}
    URMK_RENAMER_RADIUS = 7
    URMK_UI_ICON_SIZE = {"hub-badge": 16, "search-query": 32, "search-freeze": 20,
                         "save-rename": 20, "save-resume": 20}

    # Renamer sizes at 1080 lines, before the player's text scaling.
    URMK_RENAMER_TEXT = {"preview": 25, "list": 23, "record": 21,
                         "example": 23, "field-label": 20, "field-entry": 23}

    # Route map text sizes feed the same text measurement and rendering.
    URMK_ROUTE_TEXT = {
        "location": 14, "note": 15, "body": 16, "marker": 17, "small-icon": 18,
        "card-title": 19, "summary": 20, "empty": 24, "legend-marker": 26,
        "heading": 28, "heading-icon": 32,
    }
    # Compact Story line text roles give (1080-line size, minimum pixels).
    URMK_COMPACT_STORY_TEXT = {
        "quiet": (14, 12), "note": (15, 12), "body": (16, 13),
        "summary-row": (18, 13), "choice": (18, 14), "card-title": (19, 15),
        "summary": (20, 14), "fold-icon": (20, 15), "empty": (24, 18), "heading": (28, 20),
    }
    URMK_COMPACT_STORY_ICON = 32

    # Pin typeface and measured ink insets as fractions of the text size.
    # Keep these together when changing the face. Insets are left, right,
    # top and bottom; the advance and line height describe its glyph box.
    URMK_PIN_FONT = "DejaVuSans-Bold.ttf"
    URMK_PIN_DIGIT_ADVANCE = 0.70
    URMK_PIN_LINE_HEIGHT = 1.165
    URMK_PIN_DIGIT_INSETS = {
        "0": (0.0725, 0.0250, 0.190, 0.220), "1": (0.1475, 0.0375, 0.200, 0.235),
        "2": (0.1250, 0.0450, 0.185, 0.235), "3": (0.1050, 0.0425, 0.190, 0.220),
        "4": (0.0700, 0.0250, 0.200, 0.235), "5": (0.1100, 0.0400, 0.200, 0.220),
        "6": (0.0850, 0.0325, 0.190, 0.220), "7": (0.1050, 0.0425, 0.200, 0.235),
        "8": (0.0900, 0.0350, 0.190, 0.220), "9": (0.0800, 0.0375, 0.190, 0.220)}


    # Compact Story line and route map before the canvas.
    URMK_LEGACY_STORY_SHAPE = {"summary": 14, "overview": 8, "scrollbar": 3, "callout": 10,
                               "row": 8, "rail": 5, "section": 10, "card": 10, "card-stroke": 2}
    URMK_ROUTE_MAP_RADII = {"scrollbar": 3, "card": 14, "overview": 10, "summary": 14}
    URMK_LEGACY_CHIP_RADIUS = 8
    URMK_OLD_TEXT_SIZE = {"body": 24, "description": 20, "dialog-icon": 28,
                          "close": 24, "flag-value": 19, "flag-detail": 16}

    # The index deliberately inherits the game's default face.
    URMK_INDEX_TEXT = (16, "#ffffffdd", (2, "#000000aa", 0, 0))

    # MRM's Glass strip and Subtitles only. Native say fonts and speaker
    # colours take precedence where the engine already supplies them.
    URMK_TEXTBOX_GLASS = {
        "radius": 18, "rgb": (32, 35, 42), "opacity": .82,
        "rim-width": 1, "rim-rgba": (255, 255, 255, 255),
        "upper-rim": .42, "lower-rim": .26,
    }
    # Height, RGB, pivot as a percent, then pivot and final alpha (0–255).
    URMK_TEXTBOX_FADE = (160, (16, 17, 22), 70, 173, 201)
    URMK_TEXTBOX_TEXT = {
        "dialogue-size": 45, "speaker-size": 34, "dialogue-weight": "medium",
        "speaker-weight": "bold", "dialogue-ink": "#f2f3f5", "speaker-ink": "#f5d5b6",
        "outline-width": 2, "outline-ink": "#0f1013b0", "outline-drop": 1,
    }

    # Legacy compatibility palette
    # Fixed compatibility colors for the standalone gallery button,
    # old Flags controls and legacy model helpers (urm_map_colour).
    URMK_OLD_COLOURS = python_dict((
        ("gain", "#D4ADFC"),
        ("plain", "#e4e4e44c"),
        ("box", "#2a316dff"),
        ("root", "#D4ADFC"),
        ("merge", "#D4ADFC"),
        ("accent", "#D4ADFC"),
        ("ink", "#e4e4e4"),
        ("inkOnPrimary", "#0C134F"),
        ("muted", "#e4e4e4b2"),
        ("gainBg", "#dff6dd"), ("gainText", "#107c10"),
        # "You are in a part others may not see": amber, the one tone
        # URM's themes have no colour for.
        ("warnBg", "#fff4ce"), ("warnText", "#6b5a00"),
        ("lossBg", "#fde7e9"), ("lossText", "#a80000"),
        ("setBg", "#5C469C"), ("setText", "#e4e4e4"),
        ("otherBg", "#0C134F"), ("otherText", "#e4e4e4"),
        ("screen", "#0c134ff4"),
        ("screenSolid", "#0C134F"),
        ("pill", "#0C134F"), ("pillText", "#D4ADFC"),
        ("bar", "#0C134F"),
        ("scroll", "#5C469C"), ("thumb", "#D4ADFC"), ("thumbHover", "#f2cbffff"),
        # buttons, the dialog and its close button, the veil behind a
        # dialog, a description line (the styles below)
        ("button", "#0C134F"), ("buttonHover", "#2a316dff"), ("buttonEdge", "#e4e4e4"),
        ("buttonInk", "#e4e4e4"), ("buttonOff", "#000031ff"), ("buttonEdgeOff", "#e4e4e49b"),
        ("buttonInkOff", "#e4e4e49b"),
        ("dialog", "#0c134fe6"), ("dialogBar", "#d4adfce6"), ("dialogEdge", "#e4e4e44b"),
        ("close", "#a80000"), ("closeHover", "#c61e1eff"), ("closeInk", "#fde7e9"),
        ("veil", "#0c134f66"), ("description", "#e4e4e473"),
    ))

    # The screen kit renders the profile above. The matching screen parts
    # live in game_screens/16_kit.rpy.

    import math as _urmk_math

    URMK_GLASS_RANGE = (55, 99)
    _URMK_GLASS = tuple(renpy.easy.color(URMK_COLOURS["glass"]))
    _URMK_GLASS_DEFAULT = _urm_percent_value((_URMK_GLASS[3] * 100 + 127) // 255, URMK_GLASS_RANGE)
    _urm_setting_add("urmcGlassOpacity", _URMK_GLASS_DEFAULT)
    _urm_row_add("glass_opacity", "look", "MRM glass opacity",
                 u"%d\u2013%d%% \u00b7 Default %d%%" % (URMK_GLASS_RANGE + (_URMK_GLASS_DEFAULT,)),
                 (), setting="urmcGlassOpacity", order=35, percent=URMK_GLASS_RANGE, percent_release=True)

    def _urmk_glass_alpha():
        value = _urm_percent_value(_urm_setting("urmcGlassOpacity"), URMK_GLASS_RANGE)
        if value == _URMK_GLASS_DEFAULT:
            return _URMK_GLASS[3]
        return (value * 255 + 50) // 100

    URMK_TONES = ("gain", "warn", "loss", "set", "plain", "frozen", "watch", "ignored")
    _URMK_TONE_ALIAS = python_dict((("other", "plain"),))


    def urmk_tip_words(words):
        """A tooltip is text or absent, so any screen can display it safely."""
        return words if isinstance(words, (type(""), type(u""))) else None

    URMK_SCROLL_KEYS = tuple(k for k in ("rollback", "rollforward")
                             if k in (getattr(config, "keymap", None) or ()))

    class _URMKWheelGuard(renpy.display.core.Displayable):
        """Absorbs mousewheel events (buttons 4 and 5) that reach a
        backdrop so scrolling outside a URM+ window never rolls dialogue
        backward or forward, without adding a Viewport to the screen."""

        def render(self, width, height, st, at):
            return renpy.display.render.Render(0, 0)

        def event(self, ev, x, y, st):
            import pygame_sdl2
            if ev.type == pygame_sdl2.MOUSEBUTTONDOWN and getattr(ev, "button", None) in (4, 5):
                raise renpy.display.core.IgnoreEvent()
            return None
    class _URMKLook(python_object):
        pass

    urmk_look = _URMKLook()
    urmk_look.text = 1.0            # the text scale: one value for a text size setting
    urmk_look.made = python_dict()  # pictures, made once per run
    urmk_look.glass_alpha = None
    urmk_look.glass_pictures = python_dict()

    class _URMKBack(python_object):
        """A ground to draw a part on: its picture and how far its shadow
        reaches past the part on each side."""

        def __init__(self, image, left, top, right, bottom):
            self.image = image
            self.left, self.top, self.right, self.bottom = left, top, right, bottom

    def urmk_px(n):
        """n pixels on a 1080-line screen, on this game's screen."""

        return int(round(n * config.screen_height / 1080.0))

    def urmk_chip_pad():
        """The room above and below a chip's words: one line of them is
        exactly the chip's height (urmk_px(URMK_CHIP[0])) at every screen
        height and text size whose line fits; words that wrap make the
        chip taller (Neuvau, 2026-11-22)."""

        line = urmk_px(URMK_TEXT["s"][1] * urmk_look.text)
        return max(0, urmk_px(URMK_CHIP[0]) - line) // 2

    def urmk_px_cut(n):
        """n pixels on a 1080-line screen, on this game's screen, the
        fraction cut off: the sizes of the displays not yet drawn with the
        kit, as they were (urmk_px rounds). tests/check_kit.py holds it to
        URM's own scaling."""

        return int(n * (config.screen_height / 1080.0))

    def urmk_colour(token):
        if token == "glass":
            alpha = _urmk_glass_alpha()
            if alpha != _URMK_GLASS[3]:
                return _URMK_GLASS[:3] + (alpha,)
        return URMK_COLOURS[token]

    def urmk_tone(tone):
        """A tone the kit knows: the map's 'other' is plain."""

        tone = _URMK_TONE_ALIAS.get(tone, tone)
        return tone if tone in URMK_TONES else "plain"

    def _urmk_rgba(colour):
        return tuple(renpy.easy.color(URMK_COLOURS.get(colour, colour)))

    def urmk_tone_ink(tone):
        """Choose contrast-safe foreground for tone text directly on glass."""
        return URMK_COLOURS.get(urmk_tone(tone) + "-on-glass", URMK_COLOURS["ink-muted"])

    def urmk_chip_fill(tone, faded=False):
        """Keep a chip opaque even when its tone is muted."""
        fill = URMK_COLOURS[urmk_tone(tone) + "-bg"]
        if not faded:
            return fill
        key = ("faded-fill", fill)
        found = urmk_look.made.get(key)
        if found is None:
            colour, neutral = _urmk_rgba(fill), _urmk_rgba("surface-2")
            found = urmk_look.made[key] = tuple((c + n) // 2 for c, n in zip(colour, neutral))
        return found

    def urmk_chip_ink(tone, faded=False):
        return URMK_COLOURS["disabled" if faded else urmk_tone(tone) + "-ink"]

    # ---- pictures

    def _urmk_png_rows(w, h, colour_at, mirror=False):
        """The PNG's rows, one per step (its filter byte, then its pixels),
        so a painting can stop between rows (the worker). mirror: the
        picture is the same read from the right, so only the left half is
        worked out (exact: every x is a half pixel, its distance from the
        middle the same both ways). It runs on the game's thread: its range
        and tuples are as cheap as any (a thread job would need care: FINDINGS,
        Engines). A painting may stop between its rows."""

        half_w = (w + 1) // 2 if mirror else w
        for j in range(h):
            row = bytearray(1)
            left = tuple(colour_at(i, j) for i in range(half_w))
            for pixel in left:
                row.extend(pixel)
            if mirror:
                for i in range(w // 2 - 1, -1, -1):
                    row.extend(left[i])
            yield row

    def _urmk_png(w, h, colour_at, mirror=False):
        """A w x h PNG; colour_at(i, j) gives each pixel as (r, g, b, a)."""

        rows = bytearray()
        for row in _urmk_png_rows(w, h, colour_at, mirror):
            rows.extend(row)
        return _urmk_png_bytes(w, h, rows)

    def _urmk_png_bytes(w, h, rows):
        """The PNG of rows painted by _urmk_png_rows."""

        import struct
        import zlib

        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)

        return (bytes(bytearray((137, 80, 78, 71, 13, 10, 26, 10)))
                + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(rows))) + chunk(b"IEND", b""))

    def _urmk_distance(x, y, box, r):
        """How far (x, y) is outside the rounded box (negative: inside)."""

        x0, y0, x1, y1 = box
        qx = abs(x - (x0 + x1) / 2.0) - ((x1 - x0) / 2.0 - r)
        qy = abs(y - (y0 + y1) / 2.0) - ((y1 - y0) / 2.0 - r)
        d = _urmk_math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r
        return d

    def _urmk_cover(d):
        """How much of a pixel at distance d the shape covers (0 to 1)."""

        return min(1.0, max(0.0, 0.5 - d))

    def _urmk_ground_png(radius, ground, light, edge, shadow, hover):
        """See _urmk_ground_paint: the same, painted in one go."""

        w, h, at, left, top, right, bottom = _urmk_ground_paint(radius, ground, light, edge, shadow, hover)
        return _urmk_png(w, h, at, True), left, top, right, bottom

    def _urmk_lay(colour, amount, r, g, b, a):
        """colour laid over (r, g, b, a) (premultiplied, 0-1), covering
        `amount` of the pixel."""

        k = colour[3] / 255.0 * amount
        if k <= 0.0:
            return r, g, b, a
        return (colour[0] / 255.0 * k + r * (1.0 - k), colour[1] / 255.0 * k + g * (1.0 - k),
                colour[2] / 255.0 * k + b * (1.0 - k), k + a * (1.0 - k))

    def _urmk_shadow_insets(down, blur):
        return blur, max(0, blur - down), blur, blur + down

    def _urmk_ground_paint(radius, ground, light, edge, shadow, hover, layers=False):
        """A rounded part, its edge light and tone edge laid on its top, its
        shadow around it: (PNG, left, top, right, bottom), the last four how
        far the shadow reaches past the part. The part is 2r + 4 pixels
        square: the engine's Frame shrinks its borders unless the middle is
        at least two pixels (imagelike.Frame.render, 7.3.5 - 8.5)."""

        if shadow:
            down, blur = urmk_px(shadow[0]), urmk_px(shadow[1])
            left, top, right, bottom = _urmk_shadow_insets(down, blur)
            spread = max(0.5, blur / 2.0) * _urmk_math.sqrt(2.0)
        else:
            down = blur = left = right = top = bottom = 0
        side = 2 * radius + 4
        box = (left, top, left + side, top + side)
        w, h = left + side + right, top + side + bottom
        fill = _urmk_rgba(ground) if ground else None
        tone = _urmk_rgba(URMK_COLOURS.get(urmk_tone(edge) + "-accent", urmk_chip_ink(edge))) if edge else None
        rim = _urmk_rgba("glass-rim" if ground == "glass" else "line")
        dark = _urmk_rgba("window-shadow")
        veil = _urmk_rgba("accent-hover" if ground in ("accent", "warn-accent", "gain-accent") else "hover")
        band = urmk_px(URMK_EDGES["tone-band"])
        one = max(1, urmk_px(URMK_EDGES["rim"]))

        def pixel(r, g, b, a):
            if a <= 0.0:
                return (0, 0, 0, 0)
            return (int(round(r / a * 255)), int(round(g / a * 255)), int(round(b / a * 255)),
                    int(round(a * 255)))

        def at(i, j):
            x, y = i + 0.5, j + 0.5
            distance = _urmk_distance(x, y, box, radius)
            cov = _urmk_cover(distance)
            r = g = b = a = 0.0           # premultiplied, 0-1; laid bottom first
            if shadow:
                d = _urmk_distance(x, y - down, box, radius)
                r, g, b, a = _urmk_lay(dark, 0.5 * _urmk_math.erfc(d / spread) * (1.0 - cov), r, g, b, a)
            if layers:
                under = pixel(r, g, b, a)
                mask = fill[:3] + (int(round(cov * 255)),)
                r = g = b = a = 0.0
            elif fill:
                r, g, b, a = _urmk_lay(fill, cov, r, g, b, a)
            if ground == "glass":
                rim_cover = cov - _urmk_cover(one + distance)
                r, g, b, a = _urmk_lay(rim, max(0.0, rim_cover), r, g, b, a)
            if hover:
                r, g, b, a = _urmk_lay(veil, cov, r, g, b, a)
            if tone:
                r, g, b, a = _urmk_lay(tone, max(0.0, cov - _urmk_cover(_urmk_distance(x, y - band, box, radius))),
                                       r, g, b, a)
            if light:
                r, g, b, a = _urmk_lay(rim, max(0.0, cov - _urmk_cover(_urmk_distance(x, y - one, box, radius))),
                                       r, g, b, a)
            finish = pixel(r, g, b, a)
            return (under, mask, finish) if layers else finish

        return w, h, at, left, top, right, bottom

    def _urmk_glass_planes(w, h, at, pictures):
        """Paint shadow, solid fill mask, and rims into three fixed images.

        Each row shares one geometry pass. The engine scales only the fill
        mask's alpha, so a new percentage never repaints the pixels.
        """
        rows = (bytearray(), bytearray(), bytearray())
        for y in range(h):
            left = tuple(at(x, y) for x in range((w + 1) // 2))
            for row, pixels in zip(rows, zip(*left)):
                row.append(0)
                for pixel in pixels:
                    row.extend(pixel)
                for x in range(w // 2 - 1, -1, -1):
                    row.extend(pixels[x])
            yield
        pictures.extend(_urmk_png_bytes(w, h, row) for row in rows)

    def _urmk_glass_variant(key, canvas, alpha):
        # Only the three fixed image planes and the current blend are cached.
        look = urmk_look
        if look.glass_alpha != alpha:
            look.glass_alpha = alpha
            look.glass_pictures.clear()
        current = look.glass_pictures.get(key)
        if current is None:
            under, mask, over = canvas
            fill = Transform(mask, alpha=alpha / 255.0)
            current = Fixed(under, fill, over) if under is not None else fill
            look.glass_pictures[key] = current
        return current

    class _URMKGlassFallback(renpy.display.core.Displayable):
        """A solid ground within the final fill area while geometry paints."""

        def __init__(self, inset):
            super(_URMKGlassFallback, self).__init__()
            self.inset = inset
            self.fill = Solid(urmk_colour("surface"))

        def visit(self):
            return [self.fill]

        def render(self, width, height, st, at):
            left, top, right, bottom = self.inset
            fill_w, fill_h = width - left - right, height - top - bottom
            out = renpy.Render(width, height)
            if fill_w > 0 and fill_h > 0:
                out.blit(renpy.render(self.fill, fill_w, fill_h, st, at), (left, top))
            return out

    def _urmk_glass_fallback(inset):
        key = ("glass-fallback", inset)
        found = urmk_look.made.get(key)
        if found is None:
            found = urmk_look.made[key] = _URMKGlassFallback(inset)
        return found

    def _urmk_glass_job(key):
        return "glass %r" % (key,)

    def _urmk_glass_painted(_result):
        if _urmk_glass_alpha() != _URMK_GLASS[3]:
            renpy.restart_interaction()

    def _urmk_prepare_glass(key, paint):
        """Prepare new geometry between frames when the game is running."""
        if not _urmk_live():
            for _step in paint():
                pass
            return True
        job = _urmk_glass_job(key)
        if _urm_work_state(job) not in ("waiting", "running"):
            _urm_work_slices(job, paint, _urmk_glass_painted, first=True)
        return False

    def urmk_back(kind, edge=None, hover=False):
        """The ground of a part: 'window', 'card', 'bubble', 'inset', or a button's
        'main', 'plain', 'quiet'; edge: a tone for the top edge (a banner);
        hover: as pointed at or focused. Made once per run."""

        radius = urmk_px(URMK_RADIUS)
        glass = URMK_GROUNDS[kind][0] == "glass"
        alpha = _urmk_glass_alpha() if glass else _URMK_GLASS[3]
        layers = alpha != _URMK_GLASS[3]
        key = (kind, edge, hover, radius, layers)
        found = urmk_look.made.get(key)
        if layers and found is None:
            if _urmk_prepare_glass(key, lambda: _urmk_back_paint(kind, edge, hover, True, radius)):
                found = urmk_look.made[key]
            else:
                default = urmk_look.made.get((kind, edge, hover, radius, False))
                if default is not None:
                    return default
                shadow = URMK_GROUNDS[kind][2]
                inset = _urmk_shadow_insets(urmk_px(shadow[0]), urmk_px(shadow[1])) if shadow else (0, 0, 0, 0)
                return _URMKBack(_urmk_glass_fallback(inset), *inset)
        if found is None:
            for _step in _urmk_back_paint(kind, edge, hover, layers):
                pass
            found = urmk_look.made[key]
        if layers:
            image = _urmk_glass_variant(key, found.image, alpha)
            return _URMKBack(image, found.left, found.top, found.right, found.bottom)
        return found

    def _urmk_back_paint(kind, edge=None, hover=False, layers=False, radius=None):
        """Paint urmk_back's picture, a row per step, and keep it: the
        worker paints the usual ones ahead (_urmk_paint_ahead), so a screen
        opened for the first time finds them made."""

        if radius is None:
            radius = urmk_px(URMK_RADIUS)
        key = (kind, edge, hover, radius, layers)
        if key in urmk_look.made:
            return
        ground, light, shadow = URMK_GROUNDS[kind]
        w, h, at, left, top, right, bottom = _urmk_ground_paint(radius, ground, light, edge, shadow, hover, layers)
        pngs = python_list()
        if layers:
            for _step in _urmk_glass_planes(w, h, at, pngs):
                yield
        else:
            rows = bytearray()
            for row in _urmk_png_rows(w, h, at, True):
                rows.extend(row)
                yield
            pngs.append(_urmk_png_bytes(w, h, rows))
        if key in urmk_look.made:
            return
        name = "urmk_%s_%s_%d_%d_%s" % (kind, edge or "none", int(hover), radius,
                                        "planes" if layers else _URMK_GLASS[3] if ground == "glass" else "fixed")
        frames = tuple(Frame(im.Data(png, "%s_%d.png" % (name, i)), left + radius, top + radius,
                             right + radius, bottom + radius) for i, png in enumerate(pngs))
        image = frames if layers else frames[0]
        urmk_look.made[key] = _URMKBack(image, left, top, right, bottom)

    # Paint the common grounds between frames before they are used.
    URMK_GROUNDS_AHEAD = ("window", "card", "bubble", "inset", "plain", "quiet", "main", "warn", "gain")

    def _urmk_paint_ahead():
        """The worker's job: every ground of URMK_GROUNDS, at rest and
        pointed at, painted between frames once the game is up."""

        for kind in URMK_GROUNDS_AHEAD:
            for hover in (False, True):
                for _step in _urmk_back_paint(kind, None, hover):
                    yield
        yield _URMWorkDone()

    _urm_work_slices("kit pictures", _urmk_paint_ahead)

    def _urmk_glass_ahead():
        radius = urmk_px(URMK_RADIUS)
        key = ("window", None, False, radius, True)
        _urm_work_slices(_urmk_glass_job(key), lambda: _urmk_back_paint("window", layers=True, radius=radius),
                         _urmk_glass_painted)

    _urmk_glass_ahead()

    def urmk_pill(colour, radius):
        """A soft pill in one solid colour, `radius` round at each end."""

        rgba = tuple(renpy.easy.color(colour))
        key = ("pill", rgba, radius)
        found = urmk_look.made.get(key)
        if found is None:
            png = _urmk_ground_png(radius, colour, False, None, None, False)[0]
            name = "urmk_pill_%d_%s.png" % (radius, "".join("%02x" % c for c in rgba))
            found = Frame(im.Data(png, name), radius, radius)
            urmk_look.made[key] = found
        return found

    def urmk_glass_pill(radius):
        alpha = _urmk_glass_alpha()
        if alpha == _URMK_GLASS[3]:
            return urmk_pill(URMK_COLOURS["glass"], radius)
        mask = urmk_pill(_URMK_GLASS[:3] + (255,), radius)
        return _urmk_glass_variant(("glass-pill", radius), (None, mask, None), alpha)

    def urmk_ring(colour, radius, width):
        """A soft pill's outline alone, `width` thick, in one colour: an
        outlined button (the Remembered page's Freeze)."""

        rgba = tuple(renpy.easy.color(colour))
        key = ("ring", rgba, radius, width)
        found = urmk_look.made.get(key)
        if found is None:
            size = 2 * radius + 4
            box = (0, 0, size, size)

            def at(i, j):
                d = _urmk_distance(i + 0.5, j + 0.5, box, radius)
                a = max(0.0, min(1.0, 0.5 - d)) * max(0.0, min(1.0, d + width + 0.5))
                return rgba[:3] + (int(rgba[3] * a),)
            png = _urmk_png(size, size, at, True)
            name = "urmk_ring_%d_%d_%s.png" % (radius, width, "".join("%02x" % c for c in rgba))
            found = Frame(im.Data(png, name), radius + 1, radius + 1)
            urmk_look.made[key] = found
        return found

    def urmk_chip_bg(tone):
        return urmk_pill(urmk_chip_fill(tone), urmk_px(URMK_CHIP[0]) // 2)

    def urmk_card_band():
        return max(2, urmk_px(URMK_EDGES["card-band"]))

    def urmk_edged_back(tone, dashed=False):
        """A group's card: its tone's tint, round, with an edge down its
        left side in the tone's edge colour, dashed or whole, so groups side
        by side are told apart by colour and by shape (the user's B2).
        Made once per run."""

        radius = urmk_px(URMK_RADIUS)
        bar = urmk_card_band()
        dash = max(4, urmk_px(URMK_EDGES["card-dash"]))
        key = ("edged", tone, dashed, radius, bar, dash)
        found = urmk_look.made.get(key)
        if found is None:
            ground = _urmk_rgba(urmk_tone(tone) + "-tint")
            edge = _urmk_rgba(urmk_tone(tone) + "-edge")
            left = radius + bar
            w, h = left + radius + 4, 2 * radius + 2 * dash
            box = (0, 0, w, h)

            def at(i, j):
                d = _urmk_distance(i + 0.5, j + 0.5, box, radius)
                a = max(0.0, min(1.0, 0.5 - d))
                if a <= 0.0:
                    return (0, 0, 0, 0)
                if i < bar and (not dashed or (j - radius) % (2 * dash) < dash):
                    return edge[:3] + (int(edge[3] * a),)
                return ground[:3] + (int(ground[3] * a),)
            png = _urmk_png(w, h, at)
            name = "urmk_edged_%s_%d_%d_%d_%d.png" % (tone, int(dashed), radius, bar, dash)
            found = Frame(im.Data(png, name), left, radius, radius + 2, radius, tile=True)
            urmk_look.made[key] = found
        return found

    # ---- a part the player drags: where it was dropped, kept

    class _URMKDropped(python_object):
        """A drag's `dragged`: keeps where the part was dropped in a
        setting of ours, as a fraction of the screen, so it survives a
        change of window size. One per setting and level (urmk_dragged), so
        a screen sees the same one at every interaction."""

        def __init__(self, setting, every_game, room=None):
            self.setting, self.every_game, self.room = setting, every_game, room

        def __call__(self, drags, drop):
            try:
                d = drags[0]
                left, top = urmk_room(self.room)[:2]
                _urm_setting_set(self.setting, (float(d.x + left) / max(1, config.screen_width),
                                                float(d.y + top) / max(1, config.screen_height)),
                                 self.every_game)
            except Exception as error:
                print("MRM: where %s was dropped is not kept (%s)" % (self.setting, error))

    def urmk_dragged(setting, every_game=False, room=None):
        key = ("dragged", setting, bool(every_game), tuple(room or ()))
        found = urmk_look.made.get(key)
        if found is None:
            found = urmk_look.made[key] = _URMKDropped(setting, bool(every_game), room)
        return found

    def urmk_room(room):
        """A drag's room around its part, (left, top, right, bottom) at
        1080 lines, in pixels; None: none."""
        return tuple(urmk_px(n) for n in room) if room else (0, 0, 0, 0)

    def urmk_drag_at(setting, size, room=None):
        """Where the player last dropped the part kept in `setting`: the
        top left of what drags, in pixels, kept on the screen for a part
        `size` big (at 1080 lines) with its room around it (urmk_room: the
        setting keeps the part's own top left, so room that comes or goes
        never moves the part); None while it was never dropped."""
        kept = _urm_setting(setting)
        if not kept or len(kept) != 2:
            return None
        w, h = config.screen_width, config.screen_height
        left, top, right, bottom = urmk_room(room)
        return (max(0, min(int(kept[0] * w) - left, w - urmk_px(size[0]) - left - right)),
                max(0, min(int(kept[1] * h) - top, h - urmk_px(size[1]) - top - bottom)))

    # ---- styles: words and grounds that take nothing from the game's own

    def urmk_restyle():
        """Make the kit's styles; again after urmk_look.text changes (then
        renpy.style.rebuild())."""

        scale = urmk_look.text
        base = Style(style.default)
        for prop, value in (("font", URMK_FONTS["regular"]), ("color", URMK_COLOURS["ink"]), ("bold", False),
                            ("italic", False), ("underline", False), ("strikethrough", False),
                            ("outlines", []), ("drop_shadow", None), ("kerning", 0.0),
                            ("line_leading", 0), ("line_spacing", 0), ("text_align", 0.0),
                            ("first_indent", 0), ("rest_indent", 0), ("justify", False),
                            ("layout", "tex"), ("antialias", True), ("vertical", False),
                            ("min_width", 0), ("slow_cps", None), ("xalign", 0.0), ("yalign", 0.0),
                            ("background", None), ("alt", "")):
            setattr(base, prop, value)
        for prop, value in (("hinting", "auto"), ("mipmap", False)):
            try:
                setattr(base, prop, value)
            except Exception:
                pass
        style.urmk_text = base
        for name, (size, line) in URMK_TEXT.items():
            one = Style(style.urmk_text)
            px = urmk_px(size * scale)
            high = urmk_px(line * scale)
            up = int(_urmk_math.ceil(px * URMK_FONT_METRICS[0]))
            down = int(_urmk_math.ceil(px * URMK_FONT_METRICS[1]))
            above = int(round(high / 2.0 - up + px * URMK_FONT_METRICS[2] / 2.0))
            one.size = px
            one.line_leading = above
            one.line_spacing = high - up - down - above
            weight = URMK_TEXT_WEIGHTS[name]
            if weight != "regular":
                one.font = URMK_FONTS[weight]
            setattr(style, "urmk_" + name, one)
            if name in ("s", "m"):          # chips, buttons, labels: 500
                medium = Style(one)
                medium.font = URMK_FONTS["medium"]
                setattr(style, "urmk_%s_medium" % name, medium)
        icon = Style(style.urmk_text)
        icon.font = URMK_ICON_FONT
        icon.size = urmk_px(URMK_ICON * scale)
        style.urmk_icon = icon
        for name in ("urmk_frame", "urmk_button"):
            ground = Style(style.default)
            for prop, value in (("background", None), ("foreground", None), ("xpadding", 0),
                                ("ypadding", 0), ("xmargin", 0), ("ymargin", 0), ("xfill", False),
                                ("yfill", False), ("xminimum", 0), ("yminimum", 0),
                                ("xmaximum", None), ("ymaximum", None), ("xalign", 0.0),
                                ("yalign", 0.0), ("hover_sound", None), ("activate_sound", None),
                                ("focus_mask", None), ("mouse", None)):
                setattr(ground, prop, value)
            setattr(style, name, ground)

    urmk_restyle()

    # The script-index overlay keeps the game's default font and layout.
    style.urmk_index_progress = Style(style.default)
    style.urmk_index_progress.size = URMK_INDEX_TEXT[0]
    style.urmk_index_progress.color = URMK_INDEX_TEXT[1]
    style.urmk_index_progress.outlines = (URMK_INDEX_TEXT[2],)

    # ---- persistent width cache (DECISIONS 2026-11-26):
    # Cache measured text widths (plain ints in _urm_kept, never saved) keyed by
    # (text, style_name) and invalidated on window/renderer/text-scale changes.
    # Never cache Ren'Py Render objects across frames: gldraw frees/recycles GL
    # texture IDs when screens close, turning stale Renders into black boxes or
    # unrelated textures (FINDINGS.md).

    def _urmk_word_gen():
        draw = getattr(renpy.display, "draw", None)
        psize = getattr(draw, "physical_size", None) if draw is not None else None
        return (id(draw), psize, config.screen_width, config.screen_height, urmk_look.text)

    def _urmk_word_cache():
        cache = _urm_kept("word_cache", python_dict)
        gen = _urmk_word_gen()
        if cache.get("gen") != gen:
            cache["gen"] = gen
            cache["widths"] = python_dict()
        return cache

    try:
        _URMKWordBase = renpy.text.text.Text
    except Exception:
        _URMKWordBase = python_object

    class _URMKWord(_URMKWordBase):
        """A Text displayable with substitute=False that delegates rendering to
        Ren'Py's Text.render so GL textures stay managed by the engine."""

        def __init__(self, words, style="urmk_m", color=None, hover_color=None,
                     font=None, size=None, min_width=None, text_align=None,
                     xmaximum=None, **kwargs):
            text_str = u"%s" % (words,)
            kw = dict(kwargs)
            kw["style"] = style
            kw["substitute"] = False
            if color is not None:
                kw["color"] = color
            if hover_color is not None:
                kw["hover_color"] = hover_color
            if font is not None:
                kw["font"] = font
            if size is not None:
                kw["size"] = size
            if min_width is not None:
                kw["min_width"] = min_width
            if text_align is not None:
                kw["text_align"] = text_align
            if xmaximum is not None:
                kw["xmaximum"] = xmaximum
            super(_URMKWord, self).__init__(text_str, **kw)

    def urmk_word(words, style="urmk_m", **kwargs):
        return _URMKWord(words, style=style, **kwargs)

    def urmk_text_width(words, style_name="urmk_s_medium", size=None):
        """Cached pixel width of `words` in `style_name`."""
        cache = _urmk_word_cache()
        widths = cache["widths"]
        text_str = u"%s" % (words,)
        key = (text_str, style_name, size)
        found = widths.get(key)
        if found is None:
            options = {"size": size} if size is not None else {}
            found = renpy.text.text.Text(text_str, style=style_name, substitute=False, **options).size()[0]
            if len(widths) >= 4000:
                widths.clear()
            widths[key] = found
        return found

    try:
        _URMKDispBase = renpy.display.core.Displayable
    except Exception:
        _URMKDispBase = python_object

    class _URMKWorkerPump(_URMKDispBase):
        """0x0 displayable that pumps _urm_work_tick() on each drawn frame
        via renpy.redraw(self, 0) while busy, with zero screen re-evaluation
        between ticks."""

        def __init__(self, busy_fn=None):
            super(_URMKWorkerPump, self).__init__()
            self._busy_fn = busy_fn
            self._primed = False

        def render(self, width, height, st, at):
            busy = self._busy_fn() if self._busy_fn is not None else _urm_work_busy()
            if busy:
                if not self._primed and st == 0 and _urmk_live():
                    self._primed = True
                    renpy.redraw(self, 0)
                    return renpy.display.render.Render(0, 0)
                self._primed = True
                _urm_work_tick()
                still = self._busy_fn() if self._busy_fn is not None else _urm_work_busy()
                if still:
                    renpy.redraw(self, 0)
            return renpy.display.render.Render(0, 0)

    def urmk_worker_pump(busy_fn=None):
        return _URMKWorkerPump(busy_fn)

    # ---- frame first (DECISIONS 2026-11-26 "Instant windows"): a window
    # just shown draws its frame in the click's own frame, and what it holds
    # in game_screens/16_kit's urmk_later one frame after. Drawing the words
    # of a full window is what a click waited on (FINDINGS "A restart
    # redraws only the parts the screen made anew"); after the first frame
    # the engine keeps what did not change. Which parts are drawn is kept in
    # the shown screen's own cache: the engine hands it on when the screen
    # is shown again over itself, starts it afresh for a window opened anew,
    # and never saves it.

    def _urmk_live():
        """Is the game's window running? A headless picture (the checks)
        is taken in one frame: the whole window at once."""
        return getattr(getattr(renpy.game, "interface", None), "started", True)

    def urmk_held(key):
        """True while the window being drawn shows only its frame for key."""
        if not _urmk_live():
            return False
        screen = renpy.current_screen()
        if screen is None:
            return False
        drawn = screen.cache.get("_urmk_drawn")
        return drawn is None or key not in drawn

    def urmk_draw_now(key):
        """urmk_later's timer: key's part is drawn from the next frame."""
        screen = renpy.current_screen()
        if screen is not None:
            screen.cache.setdefault("_urmk_drawn", set()).add(key)
            renpy.restart_interaction()


# ---- progress overlay: the index supplies the message and refresh timing

init 999 python:

    def _urmk_index_display(st, at):
        words, again = _urmi_progress_message()
        return (Text(words, style="urmk_index_progress") if words is not None else Null(), again)

    def _urmk_index_interact():
        if not _urmi_progress_visible():
            return
        try:
            if not renpy.get_screen("urmi_progress", layer=_urmi_layer):
                renpy.show_screen("urmi_progress", _layer=_urmi_layer)
        except Exception:
            pass

    if _urmk_index_interact not in config.interact_callbacks:
        config.interact_callbacks.append(_urmk_index_interact)


# ---- the older displays' look (see the top): URM's first theme. Its own
# block, after the kit's: what it draws with is the engine's own (Solid,
# Frame, InputValue), which the kit's block does not need.

init 999 python:

    def _urmk_old_box(size, parts, borders):
        """A ground made of plain colours: parts are (colour, x, y, w, h),
        laid in order on a picture `size` big (later ones over earlier
        ones), stretched by its middle (a 9-slice Frame) past `borders`."""

        box = Fixed(xysize=size)
        for colour, x, y, w, h in parts:
            box.add(Solid(URMK_OLD_COLOURS[colour], xysize=(w, h), xpos=x, ypos=y))
        return Frame(box, *borders)

    def urmk_old_button_box(fill, edge="buttonEdge"):
        """A button's ground: `fill` inside a 2-pixel `edge`."""

        return _urmk_old_box((6, 6), ((edge, 0, 0, 2, 6), (edge, 0, 0, 6, 2),
                                      (edge, 4, 0, 2, 6), (edge, 0, 4, 6, 2),
                                      (fill, 2, 2, 2, 2)), (2, 2))

    def _urmk_old_restyle():
        """Make the older displays' styles, urmk_old_<part>: what a screen
        with style_prefix 'urmk_old' draws with."""

        c = URMK_OLD_COLOURS
        cut = urmk_px_cut

        def make(name, parent, *props):
            one = Style(parent)
            for prop, value in props:
                setattr(one, prop, value)
            setattr(style, "urmk_old_" + name, one)
            return one

        base = make("default", style.default,
                    ("background", None), ("hover_background", None),
                    ("selected_background", None), ("selected_hover_background", None),
                    ("insensitive_background", None), ("xalign", 0.0), ("yalign", 0.0),
                    ("xpadding", 0), ("ypadding", 0), ("xmargin", 0), ("ymargin", 0),
                    ("spacing", 0), ("line_spacing", 0))
        for name in ("hbox", "vbox", "label"):
            make(name, base)
        words = make("text", base, ("font", URMK_FONTS["regular"]), ("color", urmk_colour("ink")),
                     ("size", cut(URMK_OLD_TEXT_SIZE["body"])), ("text_align", 0.0), ("outlines", []), ("alt", ""))
        make("label_text", words, ("bold", True))
        icon = make("icon", words, ("font", URMK_ICON_FONT))
        make("iconSolid", icon, ("font", URMK_ICON_FONT_SOLID))
        make("description", words, ("size", cut(URMK_OLD_TEXT_SIZE["description"])), ("color", urmk_colour("ink-muted")))
        make("overlay", style.default, ("background", Solid(urmk_colour("scrim"))))
        frame = make("frame", base, ("background", Solid(c["button"])),
                     ("xpadding", cut(7)), ("ypadding", cut(5)))
        make("vscrollbar", style.vscrollbar, ("xsize", cut(15)), ("ysize", None),
             ("left_bar", Solid(urmk_colour("track"))), ("right_bar", Solid(urmk_colour("track"))),
             ("thumb", Solid(urmk_colour("thumb"))), ("hover_thumb", Solid(urmk_colour("thumb-hover"))),
             ("unscrollable", "hide"))
        button = make("button", base, ("background", urmk_old_button_box("button")),
                      ("hover_background", urmk_old_button_box("buttonHover")),
                      ("selected_idle_background", urmk_old_button_box("buttonHover")),
                      ("insensitive_background", urmk_old_button_box("buttonOff", "buttonEdgeOff")),
                      ("xpadding", cut(8)), ("ypadding", cut(4)), ("xminimum", None),
                      ("yminimum", cut(36)), ("xmaximum", None), ("ymaximum", None))
        button_text = make("button_text", words, ("color", c["buttonInk"]),
                           ("insensitive_color", c["buttonInkOff"]), ("yalign", 0.5))
        make("icon_button", button)
        make("icon_button_text", button_text, ("font", URMK_ICON_FONT),
             ("hover_font", URMK_ICON_FONT_SOLID))
        make("input", button_text)
        # the dialog (urmk_old_dialog)
        make("dialog", frame, ("xpadding", 2), ("ypadding", 2))
        make("dialogContent", frame, ("background", None), ("yoffset", cut(-20)),
             ("left_padding", cut(20)), ("right_padding", cut(20)), ("top_padding", 0),
             ("bottom_padding", cut(10)))
        make("dialogButtons", style.default, ("yoffset", cut(-40)), ("xalign", 1.0))
        close = make("dialogButton", button, ("background", Solid(c["button"])),
                     ("hover_background", Solid(c["buttonHover"])), ("ysize", cut(38)),
                     ("xpadding", cut(16)), ("ypadding", 0))
        make("dialogCloseButton", close, ("background", Solid(c["close"])),
             ("hover_background", Solid(c["closeHover"])))
        make("dialogIcon", style.urmk_old_iconSolid, ("size", cut(URMK_OLD_TEXT_SIZE["dialog-icon"])))

    _urmk_old_restyle()

    def _urmk_old_fading(trans, st, at):
        """The veil behind an older display's dialog fades in over 0.3 s
        when shown, and out over 0.3 s from where it was when hidden."""

        if getattr(trans, "hide_request", False):
            began = getattr(trans, "_urmk_out", None)
            if began is None:
                began = trans._urmk_out = (st, trans.alpha)
            done = (st - began[0]) / 0.3
            if done < 0.999999:
                trans.alpha = began[1] * (1.0 - done)
                trans.hide_response = False
                return 0
            trans.alpha = 0.0
            return None
        done = st / 0.3
        trans.alpha = done if done < 0.999999 else 1.0
        return 0 if trans.alpha < 1.0 else None

    urmk_old_fade = Transform(function=_urmk_old_fading)

    class _URMKInput(InputValue):
        """The words typed into a box of an older display. Enter is taken
        here, so it never reaches the game behind (the dialogue would move
        on). One per box and run (urmk_old_input): never held by a screen,
        so no save holds one."""

        default = True
        editable = True

        def __init__(self):
            self.words = u""

        def get_text(self):
            return self.words

        def set_text(self, words):
            self.words = words
            renpy.restart_interaction()

        def enter(self):
            raise renpy.IgnoreEvent()

    def urmk_old_input(name, fresh=False):
        """The box `name`'s words; fresh: emptied, as when its screen opens."""

        key = ("input", name)
        found = urmk_look.made.get(key)
        if found is None:
            found = urmk_look.made[key] = _URMKInput()
        if fresh:
            found.words = u""
        return found

# ---- a list built as far as it is scrolled (the speed plan: a list builds
# its first screenfuls, more as it is scrolled, never all its rows at once):
# the code view's lines, the Flags list. Search's groups share one room
# among them (50_search, _urmcp_room). Its own block: it needs only our
# memory (01_urm_door), so a check of a list loads it alone.

init 999 python:

    class _URMKRows(python_object):
        """A list's first `first` rows, `first` more each time its viewport
        (yadjustment: adj) nears its end, up to `most`. How far it is built
        is kept in our memory, never saved; top() starts it afresh."""

        def __init__(self, name, first, most=None):
            self.name, self.first, self.most = name, first, most
            self.adj = ui.adjustment(changed=self.scrolled)

        def room(self):
            return _urm_kept("rows", python_dict).get(self.name, self.first)

        def scrolled(self, value):
            adj = self.adj
            if value >= adj.range - 2 * adj.page:
                rooms = _urm_kept("rows", python_dict)
                room = rooms.get(self.name, self.first)
                if self.most is None or room < self.most:
                    rooms[self.name] = room + self.first
                    renpy.restart_interaction()
            return None

        def top(self):
            _urm_kept("rows", python_dict)[self.name] = self.first
            self.adj.change(0)
