# The code view: a scene's script lines, coloured, in a full-height panel
# at the right (UX rule 2: the code stays one click away; the user's pick
# 2b, 2026-11-22). The corner card's title opens it (urmk_code_show) with
# the lines it is about marked by a blue edge; the screen is in
# game_screens/18_code_view. It lives on our layer, draws only while the
# story runs (a game's menus carry our layer with them), and closes with
# its close button, Esc and right-click. Lines do not wrap unless the
# player turns wrapping on; the wheel scrolls up and down, Shift + wheel
# sideways, and both bars are the view's own (a game's scrollbar style can
# have no height).

init 999 python:

    import re as _urmk_code_re
    from bisect import bisect_right as _urmk_code_bisect

    URMK_CODE_SIDE = 64            # what Shift + wheel moves, at 1080 lines

    _URMK_CODE_KEYWORDS = frozenset((
        "and", "or", "not", "is", "in", "if", "elif", "else", "for", "while",
        "jump", "call", "return", "pass", "import", "from", "as", "with",
        "try", "except", "finally", "raise", "break", "continue", "del",
        "def", "class", "lambda", "global", "label", "menu", "scene", "show",
        "hide", "at", "play", "stop", "queue", "voice", "window", "pause",
        "python", "init", "define", "default", "expression", "nvl"))
    _URMK_CODE_CONSTANTS = frozenset(("True", "False", "None"))
    _URMK_CODE_TOKEN = _urmk_code_re.compile(
        r"(#.*$)"
        r"|(\"(?:[^\"\\]|\\.)*\"?|'(?:[^'\\]|\\.)*'?)"
        r"|(\b\d+(?:\.\d+)?\b)"
        r"|([A-Za-z_][\w.]*)"
        r"|(\$)")

    def _urmk_code_plain(text):
        """The game's own words as words: a `{` would start a text tag
        (tags are read even where nothing is substituted)."""

        return text.replace(u"{", u"{{")

    def _urmk_code_ink(kind, text):
        if not text:
            return u""
        return u"{color=%s}%s{/color}" % (URMK_CODE_COLOURS[kind], _urmk_code_plain(text))

    def _urmk_code_gap(text):
        """What lies between two words: spaces as they are, signs muted."""

        return _urmk_code_ink("op", text) if text.strip() else text

    def _urmk_code_line(line):
        """One line, its parts coloured."""

        out = python_list()
        at = 0
        before = u""
        for found in _URMK_CODE_TOKEN.finditer(line):
            out.append(_urmk_code_gap(line[at:found.start()]))
            at = found.end()
            word = found.group()
            if found.group(1):
                kind = "comment"
            elif found.group(2):
                kind = "string"
            elif found.group(3) or word in _URMK_CODE_CONSTANTS:
                kind = "number"
            elif found.group(5) or word in _URMK_CODE_KEYWORDS:
                kind = "keyword"
            elif before in ("jump", "call") or line[at:].lstrip().startswith(u"("):
                kind = "call"
            else:
                kind = "name"
            out.append(_urmk_code_ink(kind, word))
            before = word
        out.append(_urmk_code_gap(line[at:]))
        return u"".join(out)

    def urmk_code_words(code):
        """The code as the view shows it: every line coloured."""

        return u"\n".join(_urmk_code_line(line) for line in (code or u"").split(u"\n"))

    def urmk_code_rows(lines, marked, start, end):
        """Colour just the rows mounted by the viewport."""

        rows = python_list()
        for n, line in enumerate(lines[start:end], start):
            on = _urm_builtins.any(first <= n < end for first, end in marked)
            rows.append((n + 1, _urmk_code_line(line), on))
        return rows

    # The code's words, urmk_code: our mono font at the code's size.
    style.urmk_code = Style("urmk_text")
    style.urmk_code.font = URMK_CODE_FONT
    style.urmk_code.size = urmk_px(URMK_CODE_SIZE[0])
    style.urmk_code.line_spacing = max(0, urmk_px(URMK_CODE_SIZE[1]) - urmk_px(URMK_CODE_SIZE[0]) - urmk_px(URMK_CODE_SHAPE["line-spacing-adjustment"]))

    def urmk_code_mark():
        """A marked line's ground: the accent's edge, 3 wide, on a faint
        tint of it."""

        found = urmk_look.made.get("code_mark")
        if found is None:
            edge = urmk_px(URMK_CODE_SHAPE["marked-edge"])
            box = Fixed(Solid(URMK_COLOURS["accent-ink"], xysize=(edge, 4)),
                        Solid(URMK_CODE_COLOURS["mark"], xpos=edge, xysize=(4, 4)),
                        xysize=(edge + 4, 4))
            found = urmk_look.made["code_mark"] = Frame(box, edge, 0, 0, 0)
        return found

    def urmk_code_side(adjustment, step):
        """Shift + wheel: the lines move sideways by `step` steps."""

        adjustment.change(adjustment.value + step * urmk_px(URMK_CODE_SIDE))

    def _urmk_shift_held():
        import pygame_sdl2
        return bool(pygame_sdl2.key.get_mods() & pygame_sdl2.KMOD_SHIFT)

    class _URMKCodeSide(renpy.display.core.Displayable):
        """Shift + wheel over the code view: the lines move sideways, and
        the view does not scroll down. Read here, not with a screen `key`:
        before 7.6 the engine reads no modifier on a mouse button, and with
        developer mode on "shift_mousedown_4" stops the game."""

        def __init__(self, adjustment, **properties):
            super(_URMKCodeSide, self).__init__(**properties)
            self.adjustment = adjustment

        def render(self, width, height, st, at):
            return renpy.display.render.Render(0, 0)

        def event(self, ev, x, y, st):
            import pygame_sdl2
            if (ev.type == pygame_sdl2.MOUSEBUTTONDOWN and getattr(ev, "button", None) in (4, 5)
                    and _urmk_shift_held()):
                urmk_code_side(self.adjustment, -1 if ev.button == 4 else 1)
                raise renpy.display.core.IgnoreEvent()
            return None

    # The Code view keeps only nearby rows mounted. Blank space before and
    # after them stands for the rest of the scene. The viewport scrolls in
    # measured pixels, and the scrollbar seeks in source rows so its thumb
    # does not move when newly wrapped rows change the pixel range.
    URMK_CODE_ROOM = 44
    URMK_CODE_LEAD = 6

    class _URMKCodeRows(python_object):
        def __init__(self, count, anchor, scope):
            self.count = count
            self.scope = scope
            self.pitch = urmk_code_pitch()
            self.start = self.window(anchor[0])
            self.offsets = ()
            self.measured_start = self.start
            self.wrap = None
            self.pending = anchor
            self.seeking = False
            self.bar_place = 0
            self.adj = ui.adjustment(range=0, changed=self.scrolled, ranged=self.ranged)
            self.bar = ui.adjustment(range=0, changed=self.seek)

        def remember(self):
            self.scope["_urmkvAnchor"] = self.anchor(self.adj.value)

        def window(self, row):
            return max(0, min(row - URMK_CODE_LEAD, self.count - URMK_CODE_ROOM))

        def room(self):
            return min(self.count, self.start + URMK_CODE_ROOM)

        def anchor(self, value):
            start = self.measured_start
            first = start * self.pitch
            offsets = self.offsets
            if not offsets or value < first:
                row, within = divmod(value, self.pitch)
                return int(row), within
            local = value - first
            i = _urmk_code_bisect(offsets, local) - 1
            if i < len(offsets) - 1:
                return start + i, local - offsets[i]
            after, within = divmod(local - offsets[-1], self.pitch)
            return start + i + int(after), within

        def pixel(self, row, within):
            i = row - self.measured_start
            if not self.offsets or i < 0:
                return row * self.pitch + within
            above = self.measured_start * self.pitch
            if i >= len(self.offsets) - 1:
                return above + self.offsets[-1] + (i - len(self.offsets) + 1) * self.pitch + within
            return above + self.offsets[i] + min(within, self.offsets[i + 1] - self.offsets[i] - 1)

        def laid_out(self, start, wrap, positions, height):
            pending = self.pending
            if self.wrap is not None and self.wrap != wrap:
                row, within = self.anchor(self.adj.value)
                pending = (row, within)
                self.seeking = False
            gap = _urmk_code_spacing()[1]
            first = positions[0]
            self.offsets = tuple(y - first for y in positions) + (height + gap - first,)
            self.measured_start = start
            self.wrap = wrap
            if pending is not None:
                self.pending = None
                self.adj.value = self.pixel(*pending)
                self.remember()
                if not self.seeking:
                    self.sync_bar()

        def line_pitch(self, row):
            i = row - self.measured_start
            if 0 <= i < len(self.offsets) - 1:
                return self.offsets[i + 1] - self.offsets[i]
            return self.pitch

        def source_position(self, value):
            row, within = self.anchor(value)
            return row + within / float(self.line_pitch(row))

        def seek(self, value):
            previous = self.bar_place
            self.bar_place = value
            self.seeking = True
            if value >= self.bar.range:
                self.move(self.count, 0, seeking=True)
                return

            # Use the displayed row at the thumb's previous position as
            # the anchor. An estimate can change when the window moves,
            # including between releasing the thumb and grabbing it again.
            current = self.source_position(self.adj.value)
            if value < previous:
                target = current * value / previous
            else:
                last = self.source_position(self.adj.range)
                target = current + (last - current) * (value - previous) / (self.bar.range - previous)
            row, fraction = divmod(target, 1)
            row = int(row)
            self.move(row, fraction * self.line_pitch(row), seeking=True)

        def sync_bar(self):
            if self.bar.range and self.adj.range:
                place = self.source_position(self.adj.value) / self.source_position(self.adj.range)
                self.bar_place = min(self.bar.range, place * self.bar.range)
                self.bar.value = self.bar_place
                self.bar.update()

        def ranged(self, adj):
            self.remember()
            if adj.range and self.count <= URMK_CODE_ROOM:
                # All rows are mounted, so this thumb can use the exact size.
                content = self.offsets[-1] - _urmk_code_spacing()[1]
                self.bar.range, self.bar.page = adj.range, content - adj.range
            elif adj.range:
                # A fixed page estimate keeps the thumb stable while rows
                # are mounted or wrapped. The viewport still clips in pixels.
                page = URMK_CODE_ROOM * 3 // 4
                self.bar.range = float(max(1, self.count - page))
                self.bar.page = min(self.count, page)
            else:
                self.bar.range = 0
            if self.seeking or not adj.range:
                self.bar.update()
            else:
                self.sync_bar()

        def move(self, row, within, seeking=False):
            page = self.adj.page // self.pitch
            start = self.start
            if row < start + 3 or row + page + 3 >= self.room():
                start = self.window(row)
            if start != self.start:
                self.start = start
                self.pending = (row, within)
                renpy.restart_interaction()
            elif seeking:
                self.adj.value = self.pixel(row, within)
                self.remember()
                self.adj.update()

        def scrolled(self, value):
            row, within = self.anchor(value)
            self.scope["_urmkvAnchor"] = (row, within)
            self.seeking = False
            self.sync_bar()
            self.move(row, within)

    class _URMKCodeBody(renpy.display.layout.Container):
        """Use the engine's rendered row positions to place the saved line."""

        def __init__(self, child, rows, wrap):
            super(_URMKCodeBody, self).__init__(child)
            self.rows, self.wrap = rows, wrap
            self.start, self.end = rows.start, rows.room()

        def render(self, width, height, st, at):
            renderer = renpy.display.render
            content = renderer.render(self.child, width, height, st, at)
            w, h = content.get_size()
            if not renderer.sizing:
                offsets = self.child.offsets
                has_above = int(self.start > 0)
                has_below = self.end < self.rows.count
                rows = offsets[has_above:len(offsets) - int(has_below)]
                if rows:
                    gap = _urmk_code_spacing()[1]
                    bottom = offsets[-1][1] - gap if has_below else h
                    self.rows.laid_out(self.start, self.wrap, [y for x, y in rows], bottom)
            rv = renderer.Render(w, h)
            rv.blit(content, (0, 0))
            self.offsets = [(0, 0)]
            return rv

    class _URMKCodeBar(renpy.display.behavior.Bar):
        """A Side's sizing pass must not change the placed bar's hit area."""

        def __init__(self, adjustment):
            shape = URMK_CODE_SHAPE
            ink = URMK_CODE_COLOURS
            radius = urmk_px(shape["scrollbar-radius"])
            super(_URMKCodeBar, self).__init__(
                adjustment=adjustment, style="vscrollbar", vertical=True,
                xsize=urmk_px(shape["scrollbar-width"]), base_bar=urmk_pill(ink["bar"], radius),
                thumb=urmk_pill(ink["thumb"], radius), thumb_offset=0, unscrollable="hide",
                alt=_("viewport") + " " + _("vertical scroll"))

        def render(self, width, height, st, at):
            if not renpy.display.render.sizing:
                return super(_URMKCodeBar, self).render(width, height, st, at)
            previous = self.width, self.height, self.thumb_dim, self.hidden
            try:
                return super(_URMKCodeBar, self).render(width, height, st, at)
            finally:
                self.width, self.height, self.thumb_dim, self.hidden = previous

    def _urmk_code_state():
        # The viewport and its native bar belong to one screen's unsaved
        # cache. Only its last displayed position crosses save/load.
        screen = renpy.current_screen()
        rows = screen.cache.get("_urmk_code_rows")
        if rows is None:
            scope = screen.scope
            anchor = scope.get("_urmkvAnchor")
            if anchor is None:
                marked = scope.get("marked") or ()
                first = min(a for a, _b in marked) if marked else 0
                anchor = (max(0, first - URMK_CODE_LEAD), 0)
            count = scope["code"].count(u"\n") + 1
            rows = screen.cache["_urmk_code_rows"] = _URMKCodeRows(count, anchor, scope)
        return rows

    def _urmk_code_bar():
        cache = renpy.current_screen().cache
        bar = cache.get("_urmk_code_bar")
        if bar is None:
            bar = cache["_urmk_code_bar"] = _URMKCodeBar(_urmk_code_state().bar)
        return bar

    def _urmk_code_body(wrap):
        rows = _urmk_code_state()
        return lambda child: _URMKCodeBody(child, rows, wrap)

    def _urmk_code_spacing():
        """(pitch, gap): how far apart the view's unwrapped lines are - a
        line's ground or its words, whichever is taller, and the gap the
        game's style puts between the rows of a list."""

        key = ("code_pitch", config.screen_height)
        found = urmk_look.made.get(key)
        if found is None:
            words = renpy.text.text.Text(u"0", style="urmk_code", substitute=False).size()[1]
            try:
                gap = renpy.style.get_style("vbox").spacing or 0
            except Exception:
                gap = 0
            found = urmk_look.made[key] = (max(urmk_px(URMK_CODE_SIZE[1]), words) + gap, gap)
        return found

    def urmk_code_pitch():
        return _urmk_code_spacing()[0]

    def _urmk_code_space(count):
        return count * urmk_code_pitch() - _urmk_code_spacing()[1] if count else 0

    def urmk_code_lay(code, marked=None):
        """(text, marks) as the view shows them. code is text, or a list of
        lines with the marks counted in that list. A line holding line
        breaks (a test written over several lines) takes a row for each,
        and the marks after it move down with it: a mark is always on the
        lines it was given for."""

        if isinstance(code, (_urm_builtins.list, _urm_builtins.tuple)):
            rows = python_list()
            starts = python_list()
            for line in code:
                starts.append(len(rows))
                rows.extend((u"%s" % (line,)).split(u"\n"))
            starts.append(len(rows))
            last = len(code)
            marked = [(starts[min(a, last)], starts[min(b, last)]) for a, b in (marked or ())]
            code = u"\n".join(rows)
        return code, tuple(tuple(m) for m in (marked or ()))

    def urmk_code_show(code, title, marked=None, note=None, zorder=None):
        """Show `code` under `title` in the code view, on our layer: code is
        text or its lines (urmk_code_lay); marked, the (first, end) lines to
        mark; note, what the marks are. It opens on the first marked line.
        A view already open gives way to it. zorder, its place on our layer
        when it opens above another window."""

        code, marked = urmk_code_lay(code, marked)
        if not code or not renpy.has_screen("urmk_code_view"):
            return
        urmk_code_close()
        renpy.show_screen("urmk_code_view", code=code, title=title,
                          marked=marked, note=note,
                          _layer=_urmi_layer, _zorder=zorder)
        renpy.restart_interaction()

    def urmk_code_close():
        if renpy.get_screen("urmk_code_view", layer=_urmi_layer) is not None:
            renpy.hide_screen("urmk_code_view", layer=_urmi_layer)
            renpy.restart_interaction()
