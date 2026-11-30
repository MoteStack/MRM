# Story line canvas in the approved 800 x 600 reference space.
init 999 python:

    import time as _urmnm_canvas_time
    import pygame_sdl2 as _urmnm_canvas_events

    # On Windows Python 2, clock() provides the high-resolution wall clock.
    _urmnm_canvas_clock = getattr(_urmnm_canvas_time, "perf_counter", None)
    if _urmnm_canvas_clock is None:
        _urmnm_canvas_clock = _urmnm_canvas_time.clock if renpy.windows else _urmnm_canvas_time.time

    _URMNM_MAIN_Y = 290
    _URMNM_WORLD_TOP = 46
    _URMNM_WORLD_FOOT = 63
    _URMNM_CANVAS_TRACKS = {
        "taken": ("#006953", 3), "ahead": ("#486375", 2),
        "unknown": ("#536168", 2), "gap": ("#96A8AA", 1),
    }
    _URMNM_CANVAS_TEXT = {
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
    def _urmnm_canvas_font(words, role, scale, pointed=False):
        cache = _urm_kept("story line words", python_dict)
        generation = _urmk_word_gen()
        if cache.get(None) != generation or len(cache) > 2000:
            cache.clear()
            cache[None] = generation
        ink, _fill, size, bold = _URMNM_CANVAS_TEXT[role]
        face = "bold" if bold else "regular"
        if role in ("lines", "lines-key"):
            font = _urmn_host_face(face)
        else:
            font = URMK_FONTS[face]
        size = max(9, int(round(size * scale * urmk_look.text / 1.25)))
        link = role in ("variable", "key-variable", "target")
        key = (words, role, size, pointed)
        found = cache.get(key)
        if found is None:
            word = urmk_word(urmnm_esc_text(words), style="urmk_s", font=font, size=size,
                             color="#095B8B" if pointed else ink, underline=link,
                             min_width=0, line_leading=0, line_spacing=0, hinting="none")
            width, height = word.size()
            baseline = getattr(word.get_layout(), "baseline", size)
            found = cache[key] = (word, width, height, baseline)
        return found

    def _urmnm_canvas_count(count, advanced=None):
        if not count:
            return None
        text = u"%d line%s" % (count, "" if count == 1 else "s")
        return text if advanced is None else u"%d / %s" % (advanced, text)

    def _urmnm_canvas_quote(cue):
        return u"\u201c%s\u201d" % cue if cue else None

    class _URMNMCanvasLayout(python_object):
        def __init__(self, width, scale):
            self.width, self.height = max(1170, width), 600
            self.viewport_width = width
            self.scale = scale
            self.edges, self.figures, self.labels = python_list(), python_list(), python_list()
            self.overview_edges = ()
            self.anchors = python_dict()
            self.roles = python_set()
            self.here = None

        def rail(self, points, kind="ahead"):
            self.edges.extend((a, b, kind) for a, b in zip(points, points[1:]) if a != b)
            self.width = max(self.width, max(point[0] for point in points) + 36)

        def dot(self, x, y, kind):
            self.figures.append((kind, x, y))

        def card(self, x, y, w, h, forecast=False):
            self.figures.append(("card", x, y, w, h, forecast))
            self.roles.add("forecast" if forecast else "card")

        def span(self, words, role):
            if not words:
                return 0
            if role == "arrow":
                return 13
            _d, width, _h, _baseline = _urmnm_canvas_font(words, role, self.scale)
            extra = 9 if role == "lines" else 8 if role == "lines-key" else 12 if _URMNM_CANVAS_TEXT[role][1] else 0
            return float(width) / self.scale + extra

        def label(self, words, x, baseline, role="body", anchor=0, action=None):
            if not words:
                return 0
            width = self.span(words, role)
            left = x - anchor * width
            self.labels.append((words, left, baseline, width, role, action))
            self.roles.add(role)
            self.width = max(self.width, left + width + 26)
            return width

        def row_width(self, atoms):
            return sum(self.span(_urmnm_canvas_quote(word) if role == "lines" else word, role) + 5
                       for role, word, _action in atoms)

        def row(self, atoms, x, baseline):
            for role, words, value in atoms:
                if role == "lines":
                    words = _urmnm_canvas_quote(words)
                elif role == "operator" and words in (u"IF", u"ELSE IF"):
                    self.roles.add("guard")
                action = ("variable", value) if role == "variable" and _urm_value_viewable() else None
                x += self.label(words, x, baseline, role, action=action) + 5

        def interval(self, item, left, right, y, taken=False, at=None):
            if item is None:
                self.rail(((left, y), (right, y)))
                return
            if at is not None:
                self.here = at, y
                self.rail(((left, y), (at, y)), "taken" if item.advanced is not None else "gap")
                self.rail(((at, y), (right, y)))
            else:
                self.rail(((left, y), (right, y)), "taken" if taken else "ahead")
            x = (left + right) / 2.0 if at is None else at
            cue = _urmnm_canvas_quote(item.cue)
            count = _urmnm_canvas_count(item.count, item.advanced if at is not None else None)
            if at is None or not item.count:
                x = max(x, self.span(cue, "lines") / 2.0 + 10)
            if at is None and x <= self.viewport_width:
                half = max(self.span(cue, "lines"), self.span(count, "lines")) / 2.0
                fit = self.viewport_width - half - 9
                if fit >= left:
                    x = min(x, fit)
            self.label(count,
                       x, y - (21 if at is not None and item.advanced is not None else 17), "lines", .5)
            self.label(cue, x, y + 28, "lines", .5)

    def _urmnm_canvas_arm_h(arm, check):
        if check:
            return 59
        details = len(arm.rows) + bool(arm.hidden) + bool(arm.target or arm.ending == "unknown")
        return 39 + 24 * (details + bool(arm.cue and not arm.hidden and not arm.rows))

    def _urmnm_canvas_arm_w(layout, arm, check):
        count = layout.span(_urmnm_canvas_count(arm.count), "lines")
        cue = layout.span(_urmnm_canvas_quote(arm.cue), "lines")
        title = layout.span(arm.caption, "title")
        target = layout.span(arm.target.name, "target") + 69 if arm.target else 0
        rows = max([layout.row_width(row) for row in arm.rows] or [0])
        return max(rows + 24, title + count + 26, cue + (count if check else 0) + 28, target)

    def _urmnm_canvas_arm(layout, arm, x, y, width, anchor, check=False, key=None):
        h = _urmnm_canvas_arm_h(arm, check)
        layout.card(x, y - (19 if check else 20), width, h, arm.forecast)
        count = _urmnm_canvas_count(arm.count)
        layout.label(count, x + width - 8, y + (28 if check else 5), "lines", 1)
        baseline = y + (4 if check else 5)
        if arm.caption:
            layout.label(arm.caption, x + 12, baseline, "title")
            baseline += 25
        for row in arm.rows:
            layout.row(row, x + 12, baseline)
            baseline += 24
        if arm.hidden:
            layout.label(u"Hidden", x + 12, baseline, "hidden")
            baseline += 24
        if arm.target:
            width = layout.label(u"Jump:", x + 12, baseline, "operator")
            action = ("focus", anchor) if anchor is not None and not arm.hidden else None
            if action is not None:
                layout.anchors[(key, arm.target.name)] = anchor
            layout.label(arm.target.name, x + 18 + width, baseline, "target" if action else "label", action=action)
            baseline += 24
        elif arm.ending == "unknown":
            layout.label(u"Destination unknown", x + 12, baseline, "note")
            layout.roles.add("unknown")
        if not arm.hidden and (check or not arm.rows):
            layout.label(_urmnm_canvas_quote(arm.cue), x + 12, baseline, "lines")

    def _urmnm_canvas_branch_steps(layout, plan, fork_x, base_x, y, width, rails):
        fork = plan.fork
        join_x = base_x + width + (33 if fork.kind == "If" else 61)
        ends = python_list()
        low, high = min(y, rails[0]), max(y, rails[-1])
        layout.rail(((fork_x, low), (fork_x, high)))
        if fork.continuation is not None:
            layout.rail(((join_x, low), (join_x, high)))
        for arm, rail in zip(fork.arms, rails):
            layout.rail(((fork_x, rail), (base_x, rail)))
            end = base_x + width
            if arm.ending == "unknown":
                cap = max(543, end + 57)
                layout.rail(((end, rail), (cap, rail)), "unknown")
                layout.dot(cap, rail, "unknown")
            elif fork.continuation is not None:
                layout.rail(((end, rail), (join_x, rail)))
            elif arm.ending == "loop":
                loop_y = max(160, (rails[0] + rails[1]) / 2 + 2) if len(rails) > 1 else rail
                loop_x = end + 79
                layout.rail(((end, rail), (loop_x, rail), (loop_x, loop_y), (loop_x + 178, loop_y)))
                layout.dot(loop_x + 131, loop_y, "merge")
                ends.append((arm.target, loop_x + 131, loop_y))
            elif isinstance(arm.ending, tuple):
                return_x = max(end + 112, 598)
                layout.rail(((end, rail), (return_x, rail)))
                if arm.ending[1] is not None:
                    layout.dot(return_x, rail, "merge")
                    layout.label(u"Return", return_x, rail + 28, "note", .5)
                    layout.interval(arm.ending[1], return_x, return_x + 218, rail)
                    layout.rail(((return_x + 218, rail), (return_x + 420, rail)))
                else:
                    layout.label(u"Return", return_x + 10, rail + 5, "label")
            else:
                layout.rail(((end, rail), (end + 160, rail)))
            yield None
        if fork.continuation is not None:
            layout.dot(join_x, y, "merge")
            layout.interval(plan.tail, join_x, join_x + 232, y)
            layout.rail(((join_x + 232, y), (join_x + 460, y)))
        yield _URMSGDone(tuple(ends))

    def _urmnm_canvas_fork_steps(layout, plan):
        fork, span = plan.fork, plan.stretch
        check = fork.kind == "If"
        loops = any(arm.ending == "loop" for arm in fork.arms)
        unknown = any(arm.ending == "unknown" for arm in fork.arms)
        tall = len(fork.arms) > 2
        fork_x, base_x, minimum = (181, 212, 325) if check and tall else (210, 246, 315) if check else (
            (193, 232, 259) if loops else (232, 249, 237) if unknown and span.cue else
            (211, 228, 237) if unknown else (226, 262, 270))
        width = minimum
        for arm in fork.arms:
            width = max(width, _urmnm_canvas_arm_w(layout, arm, check))
            yield None
        if not tall:
            rails = (157, 387) if not unknown else (168, 385)
            if len(fork.arms) == 1:
                rails = (_URMNM_MAIN_Y,)
        else:
            y = 82 if check else 128
            rails = python_list()
            for at, arm in enumerate(fork.arms):
                rails.append(y)
                minimum_gap = 75 if check else 150 if at == 0 else 142
                y += max(minimum_gap, _urmnm_canvas_arm_h(arm, check) + (16 if check else 25))
            layout.height = max(layout.height, y + 43)
        middle = _URMNM_MAIN_Y
        if plan.at_fork:
            if plan.history and not span.count:
                layout.interval(plan.history, 24, fork_x, middle, taken=True)
            elif span.count or span.cue:
                layout.interval(span, 24, fork_x, middle, taken=True)
            else:
                layout.rail(((27, middle), (fork_x, middle)), "gap")
            layout.here = fork_x, middle
        elif span.advanced is not None and span.count:
            fraction = span.advanced / float(span.count)
            inset = layout.span(_urmnm_canvas_quote(span.cue), "lines") / 2.0 + 12
            start = max((inset - fraction * fork_x) / (1 - fraction),
                        112 if plan.history else 21 if fraction else 92)
            at = start + (fork_x - start) * fraction
            layout.rail(((18, middle), (start, middle)), "taken")
            if plan.history:
                layout.here = at, middle
                layout.rail(((at, middle), (fork_x, middle)))
                layout.label(_urmnm_canvas_count(plan.history.count), (18 + start)/2., middle - 17, "lines", .5)
                layout.label(_urmnm_canvas_count(span.count, None if span.advanced == 0 else span.advanced),
                             (start + fork_x)/2., middle - 17, "lines", .5)
                layout.label(_urmnm_canvas_quote(span.cue), (start + fork_x)/2., middle + 28, "lines", .5)
            else:
                layout.interval(span, start, fork_x, middle, at=at)
        else:
            layout.here = max(92, fork_x - 120), middle
            layout.interval(span, 24, fork_x, middle, at=layout.here[0])
        if check:
            layout.dot(fork_x, middle, "check")
            layout.roles.add("check")
        for one in _urmnm_canvas_branch_steps(layout, plan, fork_x, base_x, middle, width, rails):
            if isinstance(one, _URMSGDone):
                ends = one.result
            else:
                yield None
        for index, (arm, rail) in enumerate(zip(fork.arms, rails)):
            anchor = None
            if arm.target:
                known = next(((x, y) for n, x, y in ends if n is arm.target), None)
                if known is None:
                    x = base_x + width + 26 if fork.continuation is not None else max(521, base_x + width + 35)
                    known = x, rail
                    text_y = rail - 27
                    layout.label(arm.target.name, x, text_y, "label", .5)
                    layout.dot(x, rail, "merge")
                else:
                    if not any(label[0] == arm.target.name and label[4] == "label" for label in layout.labels):
                        layout.label(arm.target.name, known[0], known[1] - 20, "label", .5)
                anchor = known
            _urmnm_canvas_arm(layout, arm, base_x, rail, width, anchor, check, key=index)
            yield None

    def _urmnm_canvas_straight(layout, plan):
        middle = _URMNM_MAIN_Y
        span, arm = plan.stretch, plan.previous
        long = bool(span.count and span.count >= 20)
        if arm is not None and not long:
            width = max(246, _urmnm_canvas_arm_w(layout, arm, False))
            start = max(457, width + 160)
            direct = arm.target is not None and arm.target is span.first
            _urmnm_canvas_arm(layout, arm, 35, middle, width, (start, middle) if direct else None)
            layout.rail(((10, middle), (35, middle)), "taken")
            layout.rail(((35 + width, middle), (start, middle)), "taken")
        else:
            start = 102 if long else max(92, layout.span(_urmnm_canvas_quote(span.cue), "lines") / 2.0 + 12)
            layout.rail(((24, middle), (start, middle)), "taken" if not plan.gap else "gap")
        finish = start + (568 if long else 148 if arm else 220)
        at = start + (finish - start) * (span.advanced or 0) / float(span.count or 1)
        layout.interval(span, start, finish, middle, at=at)
        if arm is not None and arm.target is not None and arm.target is span.first:
            baseline = middle + 58
            if long:
                layout.dot(start, middle, "entry")
                progress = _urmnm_canvas_count(span.count, span.advanced)
                needed = (layout.span(progress, "lines") + layout.span(arm.target.name, "label")) / 2.0
                baseline = middle - (44 if at - start < needed + 5 else 26)
            layout.label(arm.target.name, start, baseline, "label", .5)
        if plan.tail is not None:
            layout.dot(finish, middle, "merge")
            if type(span.last).__name__ == "Return":
                layout.label(u"Return", finish, middle + 28, "note", .5)
            layout.interval(plan.tail, finish, finish + (36 if long else 226), middle)
            layout.rail(((finish + (36 if long else 226), middle), (finish + 454, middle)))
            if plan.replay and type(plan.tail.last).__name__ == "Python":
                source = getattr(plan.tail.last.code, "source", u"")
                if isinstance(source, _urmsg_texts) and source.strip() == "renpy.end_replay()":
                    layout.label(u"End Replay", finish + 436, middle - 22, "context", .5)

    def _urmnm_canvas_layout_steps(plan, width, scale):
        layout = _URMNMCanvasLayout(width, scale)
        if plan.fork is not None:
            for _step in _urmnm_canvas_fork_steps(layout, plan):
                yield None
        else:
            _urmnm_canvas_straight(layout, plan)
        if plan.gap:
            layout.label(u"No earlier history", 24, _URMNM_MAIN_Y - 21, "note")
        if plan.visit is not None and plan.visit > 1:
            layout.label(u"Visit %d" % plan.visit, 93, _URMNM_MAIN_Y + 54, "visit", .5)
        # Many world rails can land on the same pixels in the overview.
        # Keep the last paint of identical pixels and preserve crossing order.
        left, top = width - 141, config.screen_height / scale - 45
        vx, vy = 122. / layout.width, 25. / (layout.height - _URMNM_WORLD_TOP)
        projected = python_dict()
        for index, (a, b, kind) in enumerate(layout.edges):
            if kind == "gap":
                continue
            points = tuple((int(round((left + x * vx) * scale)),
                            int(round((top + (y - _URMNM_WORLD_TOP) * vy) * scale)))
                           for x, y in (a, b))
            projected[points] = index, points, _URMNM_CANVAS_TRACKS[kind][0]
            yield None
        layout.overview_edges = tuple(sorted(projected.values()))
        yield _URMSGDone(layout)

    def _urmnm_canvas_rect(render, color, radius, x, y, w, h, scale):
        # Draw the small opaque grounds directly. Creating a new kit PNG and
        # scaling its Frame on a cold render takes a frame on older Ren'Py.
        x, y = int(round(x)), int(round(y))
        width, height = max(1, int(round(w))), max(1, int(round(h)))
        frame_w, frame_h = render.get_size()
        left, top = max(0, x), max(0, y)
        crop_w = min(frame_w, x + width) - left
        crop_h = min(frame_h, y + height) - top
        if crop_w <= 0 or crop_h <= 0:
            return
        patch = renpy.Render(crop_w, crop_h)
        pen = patch.canvas()
        x, y = x - left, y - top
        right, bottom = x + width - 1, y + height - 1
        r = min(max(1, int(round(radius * scale))), (width - 1) // 2, (height - 1) // 2)
        if r:
            inset = max(1, int(round(r * .29)))
            pen.polygon(color, (
                (x + r, y), (right - r, y), (right - inset, y + inset), (right, y + r),
                (right, bottom - r), (right - inset, bottom - inset), (right - r, bottom),
                (x + r, bottom), (x + inset, bottom - inset), (x, bottom - r),
                (x, y + r), (x + inset, y + inset)))
        else:
            pen.rect(color, (x, y, width, height))
        render.blit(patch, (left, top))

    class _URMNMCanvas(renpy.Displayable):
        def __init__(self, plan, plain, anchor):
            super(_URMNMCanvas, self).__init__()
            self.plain = plain
            self.anchor = anchor
            self.pose = (0.0, 0.0, 1.0)
            self.saved = None
            self.target = None
            self.target_key = None
            self.stamp = None
            self.refreshing = False
            self.press = None
            self.pointed = None
            self.hits = ()
            self.scale = min(config.screen_width / 800.0, config.screen_height / 600.0)
            self.view_w = config.screen_width / self.scale
            self.view_h = config.screen_height / self.scale
            initial = _urmsg_drain(_urmnm_canvas_layout_steps(plan, self.view_w, self.scale))
            self.set_plan(plan, initial)

        def set_plan(self, plan, layout):
            self.plan, self.map = plan, layout
            self.refreshing = False
            if self.target_key is not None:
                self.target = layout.anchors.get(self.target_key)
                if self.target is None:
                    self.back()
            self.move(*self.pose)

        def limits(self, zoom):
            return (max(0, self.map.width - self.view_w / zoom),
                    max(0, self.map.height - self.view_h / zoom))

        def move(self, x, y, zoom):
            xmax, ymax = self.limits(zoom)
            self.pose = (max(0, min(x, xmax)), max(0, min(y, ymax)), zoom)
            renpy.redraw(self, 0)

        def lookup(self, point):
            if self.saved is not None:
                return
            self.saved = self.pose
            self.target = point
            self.target_key = next((key for key, where in self.map.anchors.items() if where == point), None)
            zoom = 1.3
            self.move(point[0] - self.view_w / (2 * zoom),
                      point[1] - _URMNM_MAIN_Y / zoom, zoom)

        def back(self):
            if self.saved is None:
                return False
            pose, self.saved = self.saved, None
            self.target = None
            self.target_key = None
            self.move(*pose)
            return True

        def world(self, pos):
            x, y, zoom = self.pose
            return ((pos[0] - x) * self.scale * zoom,
                    ((pos[1] - y) * zoom - _URMNM_WORLD_TOP) * self.scale)

        def near(self, a, b, pad=0):
            x, y = self.world(a)
            x2, y2 = self.world(b)
            return (max(x, x2) >= -pad and min(x, x2) <= self.view_w * self.scale + pad
                    and max(y, y2) >= -pad and min(y, y2) <=
                    (self.view_h - _URMNM_WORLD_TOP - _URMNM_WORLD_FOOT) * self.scale + pad)

        def edge(self, canvas, a, b, kind, scale, origin, bounds):
            left, top = origin
            w, h = bounds
            x0, y0 = a[0] * scale - left, a[1] * scale - top
            x1, y1 = b[0] * scale - left, b[1] * scale - top
            if (max(x0, x1) < -3 or min(x0, x1) > w + 3 or
                    max(y0, y1) < -3 or min(y0, y1) > h + 3):
                return
            ink, thick = _URMNM_CANVAS_TRACKS[kind]
            width = max(1, int(round(thick * scale)))
            if kind in ("gap", "taken"):
                canvas.line(ink, (round(x0), round(y0)), (round(x1), round(y1)), width)
                return
            horizontal = y0 == y1
            low, high = sorted((x0, x1) if horizontal else (y0, y1))
            step = max(3., 10 * scale)
            limit = w if horizontal else h
            start = low + max(0, int((0 - low) / step)) * step
            while start <= min(high, limit):
                stop = min(start + 6 * scale, high)
                if horizontal:
                    canvas.line(ink, (round(start), round(y0)), (round(stop), round(y0)), width)
                else:
                    canvas.line(ink, (round(x0), round(start)), (round(x0), round(stop)), width)
                start += step

        def mark(self, canvas, kind, x, y, scale):
            x, y = int(round(x)), int(round(y))
            px = lambda n: max(1, int(round(n * scale)))
            if kind == "check":
                r = px(8)
                canvas.polygon("#774705", ((x, y - r), (x + r, y), (x, y + r), (x - r, y)))
            elif kind == "here":
                canvas.circle("#185499", (x, y), px(11))
                canvas.circle("#EDF6FF", (x, y), px(9))
                canvas.circle("#185499", (x, y), px(5))
            elif kind == "unknown":
                canvas.circle("#536168", (x, y), px(5))
                canvas.circle("#EEF2EF", (x, y), px(3))
            elif kind == "focus":
                canvas.circle("#805412", (x, y), px(15), max(1, int(round(2*self.scale))))
            elif kind == "entry":
                canvas.circle("#006953", (x, y), px(5))
            else:
                canvas.circle("#486375", (x, y), px(4))

        def figure(self, render, canvas, values):
            kind, x, y = values[:3]
            scale = self.scale * self.pose[2]
            if kind == "card":
                w, h, muted = values[3:]
                muted = muted and not self.refreshing
                if not self.near((x, y), (x + w, y + h), 2):
                    return
                x, y = self.world((x, y))
                w, h = w * scale, h * scale
                edge = (3 if muted else 1) * scale
                _urmnm_canvas_rect(render, "#247657" if muted else "#96A8AA", 7, x, y, w, h, scale)
                _urmnm_canvas_rect(render, "#EEF2EF", 6, x + edge, y + edge,
                                    w - 2 * edge, h - 2 * edge, scale)
            elif self.near((x, y), (x, y), 18 * scale):
                left, top = self.world((x, y))
                self.mark(canvas, kind, left, top, scale)

        def word(self, render, words, x, y, role, scale, st, at, pointed=False):
            word, w, h, baseline = _urmnm_canvas_font(words, role, scale, pointed)
            fill = _URMNM_CANVAS_TEXT[role][1]
            pad = 0
            if fill:
                is_lines = role in ("lines", "lines-key")
                key = role == "lines-key"
                pad = scale * (4 if key else 5 if is_lines else 6)
                extra = scale * (8 if key else 9 if is_lines else 12)
                top = y - scale * (12 if key else 13 if is_lines else 15)
                height = scale * (17 if key else 18 if is_lines else 21)
                _urmnm_canvas_rect(render, fill, 3 if is_lines else 5, x, top,
                                    w + extra, height, scale)
            render.blit(renpy.render(word, max(1, int(w)), max(1, int(h)), st, at),
                        (int(round(x + pad)), int(round(y - baseline))))
            return w + pad * 2

        def legend(self, root, canvas, st, at):
            scale = self.scale
            ox, y = 10, self.view_h - 56
            roles = self.map.roles
            entries = [
                ("taken", u"Taken", "key"), ("here", u"Here", "key"),
                ("ahead", u"Ahead", "key"),
            ]
            for needed, mark, title, role in (
                ("lines", None, u"Lines", "lines-key"),
                ("card", "card", u"Choice", "key"),
                ("variable", None, u"Variable", "key-variable"),
                ("current", None, u"Current", "key-current"),
                ("check", "check", u"Check", "key"),
                ("met", None, u"Met", "met"),
                ("unmet", None, u"Unmet", "unmet"),
                ("forecast", "forecast", u"Forecast", "key-forecast"),
                ("loss", None, u"Loss", "loss"),
                ("gain", None, u"Gain", "gain"),
                ("set", None, u"Set", "set"),
                ("hidden", None, u"Hidden", "hidden"),
                ("unknown", "unknown", u"Destination unknown", "key"),
            ):
                present = needed in roles or (needed == "check" and "guard" in roles)
                if present and not (needed == "card" and "check" in roles):
                    entries.append((mark, title, role))
            slots = python_list()
            x = ox + 10
            for mark, words, role in entries:
                inset = 20 if mark and mark != "forecast" else 0
                advance = self.map.span(words, role) + inset + 11
                if x + advance > self.view_w - 156:
                    break
                slots.append((x, inset, advance, mark, words, role))
                x += advance
            _urmnm_canvas_rect(root, "#F3F7F7", 6, ox*scale, y*scale, (x-ox+12)*scale, 40*scale, scale)
            _urmnm_canvas_rect(root, "#E5EDED", 5, (ox+1)*scale, (y+1)*scale, (x-ox+10)*scale, 38*scale, scale)
            for left, inset, advance, mark, words, role in slots:
                x, base = left * scale, (y + 26) * scale
                line_y = int(round((y + 22) * scale))
                if mark in ("taken", "ahead"):
                    col, thick = _URMNM_CANVAS_TRACKS[mark]
                    width = max(1, int(round(thick * scale)))
                    for start in ((0,) if mark == "taken" else (0, 10)):
                        end = start + (15 if mark == "taken" else 6)
                        canvas.line(col, (round(x + start*scale), line_y),
                                    (round(x + end*scale), line_y), width)
                    if mark == "taken":
                        canvas.circle(col, (int(round(x + 8*scale)), line_y), max(1, int(round(3*scale))))
                elif mark in ("here", "check", "unknown"):
                    self.mark(canvas, mark, x + (8 if mark == "here" else 6)*scale, line_y,
                              scale * (.96 if mark == "here" else .65 if mark == "check" else 1.))
                elif mark == "card":
                    _urmnm_canvas_rect(root, "#96A8AA", 2, x, line_y - 6*scale, 13*scale, 12*scale, scale)
                    _urmnm_canvas_rect(root, "#EEF2EF", 1, x+scale, line_y - 5*scale, 11*scale, 10*scale, scale)
                elif mark == "forecast":
                    w = (advance - 5) * scale
                    _urmnm_canvas_rect(root, "#247657", 3, x - 5*scale, base - 14*scale, w, 21*scale, scale)
                    _urmnm_canvas_rect(root, "#EEF2EF", 2, x - 3*scale, base - 12*scale, w - 4*scale, 17*scale, scale)
                self.word(root, words, x + inset*scale, base, role, scale, st, at)

        def overview(self, root, canvas):
            scale = self.scale
            left, top = self.view_w - 147, self.view_h - 48
            x, y, zoom = self.pose
            wi, hi = self.map.width, self.map.height - _URMNM_WORLD_TOP
            vx, vy = 122. / wi, 25. / hi
            _urmnm_canvas_rect(root, "#F4F8F8", 5, left*scale, top*scale, 135*scale, 32*scale, scale)
            _urmnm_canvas_rect(root, "#E5EDED", 5, (left+1)*scale, (top+1)*scale, 133*scale, 30*scale, scale)
            for _index, (p, q), ink in self.map.overview_edges:
                canvas.line(ink, p, q, 1)
            box = ((left + 6 + x*vx)*scale, (top + 3 + y*vy)*scale,
                   self.view_w*vx*scale/zoom, (self.view_h - _URMNM_WORLD_TOP - _URMNM_WORLD_FOOT)*vy*scale/zoom)
            canvas.rect("#185499", tuple(int(round(v)) for v in box), 1)
            track = (self.view_h - 6) * scale
            thumb = self.view_w / zoom * vx * self.view_w / 122.
            thumb_x = x * self.view_w / wi
            _urmnm_canvas_rect(root, "#82949C", 2, 0, track, self.view_w*scale, 6*scale, scale)
            _urmnm_canvas_rect(root, "#D7E2E4", 2, thumb_x*scale, track, thumb*scale, 6*scale, scale)

        def render(self, width, height, st, at):
            scale = self.scale
            width, height = config.screen_width, config.screen_height
            root = renpy.Render(width, height)
            ground = Solid("#AEB7B9" if self.plain else "#E2EAE9D3")
            root.blit(renpy.render(ground, width, height, st, at), (0, 0))
            wx = int(round(_URMNM_WORLD_TOP*scale))
            world_h = height - wx - int(round(_URMNM_WORLD_FOOT*scale))
            world = renpy.Render(width, world_h)
            canvas = world.canvas()
            x, y, zoom = self.pose
            zoom_scale = scale * zoom
            origin = x * zoom_scale, y * zoom_scale + _URMNM_WORLD_TOP * scale
            for a, b, kind in self.map.edges:
                self.edge(canvas, a, b, kind, zoom_scale, origin, (width, world_h))
            for shape in self.map.figures:
                self.figure(world, canvas, shape)
            hits = python_list()
            for words, x, y, w, role, action in self.map.labels:
                if self.refreshing and role in (
                        "current", "met", "unmet", "hidden", "loss", "gain", "set", "arrow"):
                    continue
                if not self.near((x, y - 25), (x + w, y + 7)):
                    continue
                px, py = self.world((x, y))
                if role == "arrow":
                    arrow_w = max(3, int(round(13*zoom_scale)))
                    rise = max(1, int(round(3*zoom_scale)))
                    arrow = renpy.Render(arrow_w, rise * 2 + 1)
                    pen = arrow.canvas()
                    right = arrow_w - 1
                    color = _URMNM_CANVAS_TEXT[role][0]
                    pen.line(color, (0, rise), (right, rise))
                    pen.lines(color, False, ((right-rise, 0), (right, rise), (right-rise, rise*2)))
                    world.blit(arrow, (int(round(px)), int(round(py - 4*zoom_scale)) - rise))
                    continue
                word_w = self.word(world, words, px, py, role, zoom_scale, st, at,
                                   action is not None and action == self.pointed)
                if action:
                    hits.append((action, px, max(wx, py - 18*zoom_scale + wx),
                                 word_w, min(25*zoom_scale, world_h - py + 18*zoom_scale)))
            if self.map.here:
                self.figure(world, canvas, ("here",) + self.map.here)
            if self.target:
                self.figure(world, canvas, ("focus",) + self.target)
            root.blit(world.subsurface((0, 0, width, world_h)), (0, wx))

            overlay = renpy.Render(width, height)
            chrome = overlay.canvas()
            chrome.lines("#006953", False, tuple((round(x*scale), round(y*scale))
                                                 for x, y in ((15,24), (19,20), (23,22), (30,15))),
                         max(1, int(round(2*scale))))
            self.word(root, URMK_STORY_WORDS, 38*scale, 28*scale, "header", scale, st, at)
            context = u"Replay" if self.plan.replay else u"Main play"
            if self.plan.note:
                context += u" \u00b7 " + self.plan.note
            self.word(root, context, 149*scale, 27*scale,
                      "context", scale, st, at)
            if self.saved is not None:
                left = self.view_w - 295
                words = u"\u2039  Back to map"
                label_width = max(121, self.map.span(words, "context") + 18)
                _urmnm_canvas_rect(root, "#566E7E", 2, left*scale, 12*scale,
                                    label_width*scale, 31*scale, scale)
                _urmnm_canvas_rect(root, "#F6F6EF", 2, (left+1)*scale, 13*scale,
                                    (label_width-2)*scale, 29*scale, scale)
                self.word(root, words, (left+9)*scale, 33*scale, "context", scale, st, at,
                          self.pointed == ("back", None))
                hits.append((("back", None), left*scale, 12*scale, label_width*scale, 31*scale))
            left = self.view_w - 37
            _urmnm_canvas_rect(root, "#E9F0F1", 5, left*scale, 8*scale, 26*scale, 24*scale, scale)
            _urmnm_canvas_rect(root, "#D5DFE1", 5, (left+1)*scale, 9*scale, 24*scale, 22*scale, scale)
            radius = 5 * scale
            x, y = (left + 13)*scale, 20*scale
            color = "#095B8B" if self.pointed == ("close", None) else "#152F3A"
            for side in (-1, 1):
                chrome.line(color, (round(x-radius), round(y-side*radius)),
                            (round(x+radius), round(y+side*radius)), max(1, int(round(2*scale))))
            hits.append((("close", None), left*scale, 8*scale, 26*scale, 24*scale))
            self.legend(root, chrome, st, at)
            self.overview(root, chrome)
            root.blit(overlay, (0, 0))
            self.hits = tuple(hits)
            return root

        def action(self, hit):
            if hit is None:
                return
            what, value = hit
            if what == "focus":
                self.lookup(value)
            elif what == "variable":
                urmnm_open_value(value)
            elif what == "back":
                self.back()
            elif what == "close":
                urmnm_story_close()

        def hit(self, x, y):
            return next((action for action, a, b, w, h in reversed(self.hits)
                         if a <= x <= a+w and b <= y <= b+h), None)

        def event(self, ev, x, y, st):
            e = _urmnm_canvas_events
            mx, my, zoom = self.pose
            if ev.type == e.KEYDOWN:
                key = ev.key
                shift = getattr(ev, "mod", 0) & e.KMOD_SHIFT
                step = (160 if shift else 40) / zoom
                arrows = {e.K_LEFT: (-step, 0), e.K_RIGHT: (step, 0),
                          e.K_UP: (0, -step), e.K_DOWN: (0, step)}
                if key in arrows:
                    dx, dy = arrows[key]
                    self.move(mx + dx, my + dy, zoom)
                elif key in (e.K_HOME, e.K_END):
                    self.move(0 if key == e.K_HOME else self.limits(zoom)[0], my, zoom)
                elif key == e.K_ESCAPE:
                    if not self.back():
                        urmnm_story_close()
                elif key in (e.K_RETURN, e.K_KP_ENTER):
                    if not self.back():
                        action = self.pointed or next((hit[0] for hit in self.hits if hit[0][0] == "focus"), None)
                        self.action(action)
                elif key == e.K_TAB:
                    links = tuple(h[0] for h in self.hits)
                    pos = links.index(self.pointed) if self.pointed in links else -1
                    self.pointed = links[(pos + (-1 if shift else 1)) % len(links)] if links else None
                    renpy.redraw(self, 0)
                else:
                    return None
                raise renpy.IgnoreEvent()
            if ev.type == e.MOUSEMOTION:
                if self.press is not None:
                    px, py, hold_x, hold_y, action, moved = self.press
                    if moved or (x-px)**2 + (y-py)**2 > 16:
                        if action == ("scroll", None):
                            self.move(hold_x + (x-px) * self.map.width / (self.view_w*self.scale), hold_y, zoom)
                        elif _URMNM_WORLD_TOP*self.scale <= py < (self.view_h-_URMNM_WORLD_FOOT)*self.scale:
                            self.move(hold_x - (x-px)/(zoom*self.scale), hold_y - (y-py)/(zoom*self.scale), zoom)
                        self.press = (px, py, hold_x, hold_y, action, True)
                else:
                    pointed = self.hit(x, y)
                    if pointed != self.pointed:
                        self.pointed = pointed
                        renpy.redraw(self, 0)
                return None
            if ev.type == getattr(e, "MOUSEWHEEL", -1):
                delta = (getattr(ev, "x", 0) or -getattr(ev, "y", 0)) * 40 / zoom
                self.move(mx + delta, my, zoom)
                raise renpy.IgnoreEvent()
            if ev.type == e.MOUSEBUTTONDOWN:
                if ev.button in (4, 5):
                    self.move(mx + (40 if ev.button == 5 else -40)/zoom, my, zoom)
                elif ev.button == 1:
                    action = ("scroll", None) if y >= (self.view_h - 6)*self.scale else self.hit(x, y)
                    self.press = (x, y, mx, my, action, False)
                raise renpy.IgnoreEvent()
            if ev.type == e.MOUSEBUTTONUP:
                if ev.button == 1 and self.press is not None:
                    _px, _py, _mx, _my, action, moved = self.press
                    self.press = None
                    if not moved and action == self.hit(x, y):
                        self.action(action)
                elif ev.button == 3 and not self.back():
                    urmnm_story_close()
                raise renpy.IgnoreEvent()
            return None

    def _urmnm_canvas_state():
        return _urm_kept("story line canvas", python_dict)

    def _urmnm_canvas_active():
        view = _urmnm_canvas_state().get("view")
        if view is not None:
            context = renpy.game.context()
            if view.anchor == (_urmnm_route_owner(), context.current, _urmnm_route_caller(context)):
                return view
        return None

    def urmnm_canvas_view():
        view = _urmnm_canvas_active()
        if view is not None:
            stamp = _urm_store_stamp()
            if stamp != view.stamp:
                current, caller, receipts = _urmnm_route_live()
                # A different store state cannot inherit the old
                # presenter's observed omissions.
                _urmnm_canvas_read(view, current, caller, receipts, (), bool(store._in_replay), stamp)
        return view

    def _urmnm_canvas_job(width, scale, current, caller, receipts, hidden, replay):
        for result in _urmnm_route_plan_steps(current, caller, receipts, hidden, replay):
            if isinstance(result, _URMSGDone):
                plan = result.result
            else:
                yield None
        for result in _urmnm_canvas_layout_steps(plan, width, scale):
            if isinstance(result, _URMSGDone):
                yield _URMWorkDone((plan, result.result))
                return
            yield None

    def _urmnm_canvas_release():
        pending = _urmnm_canvas_state().pop("pending", None)
        if pending is not None:
            pending["steps"].close()
            pending.clear()

    def _urmnm_canvas_slice(pending):
        steps = pending["steps"]
        stop = _urmnm_canvas_clock() + .004
        for result in steps:
            if isinstance(result, _URMWorkDone):
                pending["result"] = result.result
                del result
                yield _URMWorkDone()
                return
            if _urmnm_canvas_clock() >= stop:
                # Leave time for the engine to draw the next interaction.
                yield _URM_WORK_WAIT
                stop = _urmnm_canvas_clock() + .004
            else:
                yield None

    def _urmnm_canvas_done(pending):
        if pending is not _urmnm_canvas_state().get("pending"):
            return
        result = pending.get("result")
        stamp = pending["stamp"]
        _urmnm_canvas_release()
        view = _urmnm_canvas_active()
        if (result is not None and view is not None
                and stamp == view.stamp and stamp == _urm_store_stamp()):
            view.set_plan(*result)

    def _urmnm_canvas_read(view, current, caller, receipts, hidden, replay, stamp):
        _urm_work_cancel("story line")
        _urmnm_canvas_release()
        view.stamp = stamp
        view.refreshing = True
        steps = _urmnm_canvas_job(view.view_w, view.scale, current, caller, receipts, hidden, replay)
        stop = _urmnm_canvas_clock() + .0035
        for result in steps:
            if isinstance(result, _URMWorkDone):
                view.set_plan(*result.result)
                steps.close()
                return
            if _urmnm_canvas_clock() >= stop:
                break
        renpy.redraw(view, 0)
        pending = python_dict(steps=steps, stamp=stamp)
        _urmnm_canvas_state()["pending"] = pending
        _urm_work_slices("story line", lambda: _urmnm_canvas_slice(pending),
                         lambda _unused: _urmnm_canvas_done(pending), True)

    def _urmnm_canvas_open():
        current, caller, receipts = _urmnm_route_live()
        if current is None or (type(current).__name__ != "Menu" and not _urmnm_route_say(current)):
            return False
        context = renpy.game.context()
        replay = bool(store._in_replay)
        hidden = tuple(_urmn_hidden(current)) if type(current).__name__ == "Menu" else ()
        plain = not bool(context.scene_lists.layers.get("master"))
        cue = _urmnm_route_cue(_urmnm_route_local(current))
        stretch = _URMNMRouteStretch(None, cue, None, current, current)
        anchor = _urmnm_route_owner(), current.name, caller
        view = _URMNMCanvas(_URMNMRoutePlan(stretch, None, None, None, False, replay, None,
                                           not receipts, None, _urmnm_route_context_note(current, caller)),
                            plain, anchor)
        _urmnm_canvas_state()["view"] = view
        _urmnm_canvas_read(view, current, caller, receipts, hidden, replay, _urm_store_stamp())
        return True

    def _urmnm_canvas_close():
        _urmnm_canvas_release()
        _urmnm_canvas_state().pop("view", None)
