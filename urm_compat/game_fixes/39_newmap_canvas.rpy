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
    def _urmnm_canvas_font(words, role, scale, pointed=False):
        cache = _urm_kept("story line words", python_dict)
        generation = _urmk_word_gen()
        if cache.get(None) != generation or len(cache) > 2000:
            cache.clear()
            cache[None] = generation
        ink, _fill, size, bold = URMK_STORY_TEXT[role]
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
                             color=urmk_colour("story-link-hover") if pointed else ink, underline=link,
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
            self.origin = (0, 0)
            self.frontier = ()

        def rail(self, points, kind="ahead"):
            self.edges.extend((a, b, kind) for a, b in zip(points, points[1:]) if a != b)
            self.width = max(self.width, max(point[0] for point in points) + 36)
            self.height = max(self.height, max(point[1] for point in points) + _URMNM_WORLD_FOOT + 44)

        def dot(self, x, y, kind):
            self.figures.append((kind, x, y))

        def stop(self, left, y):
            cap = left + 54
            self.rail(((left, y), (cap, y)), "unknown")
            self.dot(cap, y, "unknown")
            self.label(u"Continuation unknown", cap + 11, y + 5, "note")
            self.roles.add("unknown")

        def card(self, x, y, w, h, forecast=False):
            self.figures.append(("card", x, y, w, h, forecast))
            self.height = max(self.height, y + h + _URMNM_WORLD_FOOT + 12)
            self.roles.add("forecast" if forecast else "card")

        def span(self, words, role):
            if not words:
                return 0
            if role == "arrow":
                return 13
            _d, width, _h, _baseline = _urmnm_canvas_font(words, role, self.scale)
            extra = 9 if role == "lines" else 8 if role == "lines-key" else 12 if URMK_STORY_TEXT[role][1] else 0
            return float(width) / self.scale + extra

        def label(self, words, x, baseline, role="body", anchor=0, action=None):
            if not words:
                return 0
            width = self.span(words, role)
            left = x - anchor * width
            self.labels.append((words, left, baseline, width, role, action))
            self.roles.add(role)
            self.width = max(self.width, left + width + 26)
            self.height = max(self.height, baseline + _URMNM_WORLD_FOOT + 12)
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
                if role == "target" and isinstance(value, tuple) and value[0] == "stock-arm":
                    action = value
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

    def _urmnm_canvas_branch_steps(layout, fork, fork_x, base_x, y, width, rails, key):
        end = base_x + width
        join_x = end + (33 if fork.kind == "If" else 61)
        exits = python_list()
        low, high = min(y, rails[0]), max(y, rails[-1])
        layout.rail(((fork_x, low), (fork_x, high)))
        join = fork.continuation
        if join is not None:
            layout.rail(((join_x, low), (join_x, high)))
        for at, (arm, rail) in enumerate(zip(fork.arms, rails)):
            layout.rail(((fork_x, rail), (base_x, rail)))
            anchor = None
            if arm.ending == "unknown":
                cap = end + 57
                layout.rail(((end, rail), (cap, rail)), "unknown")
                layout.dot(cap, rail, "unknown")
            elif arm.next is not None:
                if arm.target:
                    anchor = end + 35, rail
                if arm.ending == "return":
                    finish = end + 104
                    layout.rail(((end, rail), (finish, rail)))
                    layout.label(u"Return", finish, rail + 28, "note", .5)
                    exits.append((arm.next, (finish, rail)))
                else:
                    exits.append((arm.next, (end, rail)))
            elif join is not None:
                layout.rail(((end, rail), (join_x, rail)))
                if arm.target:
                    anchor = end + 26, rail
            elif arm.ending == "loop":
                loop_x, loop_y = end + 79, rail + 58
                layout.rail(((end, rail), (loop_x, rail), (loop_x, loop_y), (loop_x + 178, loop_y)))
                anchor = loop_x + 131, loop_y
            else:
                layout.rail(((end, rail), (end + 160, rail)))
                if arm.target:
                    anchor = end + 35, rail
            if anchor is not None:
                layout.dot(anchor[0], anchor[1], "merge")
            _urmnm_canvas_arm(layout, arm, base_x, rail, width, anchor, fork.kind == "If", (key, at))
            yield None
        if join is not None:
            layout.dot(join_x, y, "merge")
            exits.append((join, (join_x, y)))
        yield _URMSGDone(tuple(exits))

    def _urmnm_canvas_fork_steps(layout, fork, x, y, root=False, cue=False, key=None):
        check = fork.kind == "If"
        loops = _urm_builtins.any(arm.ending == "loop" for arm in fork.arms)
        unknown = _urm_builtins.any(arm.ending == "unknown" for arm in fork.arms)
        tall = len(fork.arms) > 2
        if root:
            fork_x, base_x, minimum = (181, 212, 325) if check and tall else (210, 246, 315) if check else (
                (193, 232, 259) if loops else (232, 249, 237) if unknown and cue else
                (211, 228, 237) if unknown else (226, 262, 270))
            fork_x, base_x = x + fork_x, x + base_x
        else:
            fork_x, base_x, minimum = x, x + 36, 270
        width = minimum
        for arm in fork.arms:
            width = max(width, _urmnm_canvas_arm_w(layout, arm, check))
            yield None
        if root and len(fork.arms) <= 2:
            rails = (y,) if len(fork.arms) == 1 else (y - 133, y + 97) if not unknown else (y - 122, y + 95)
        else:
            rails = python_list()
            step = y - (208 if root and check else 162 if root else 0)
            for arm in fork.arms:
                rails.append(step)
                step += max(75 if check else 142, _urmnm_canvas_arm_h(arm, check) + 22)
            if not root:
                shift = int((rails[-1] - rails[0]) / 2)
                rails = tuple(rail - shift for rail in rails)
        if check:
            layout.dot(fork_x, y, "check")
            layout.roles.add("check")
        for result in _urmnm_canvas_branch_steps(layout, fork, fork_x, base_x, y, width, rails, key):
            if isinstance(result, _URMSGDone):
                yield _URMSGDone((fork_x, result.result))
            else:
                yield None

    def _urmnm_canvas_history(layout, past, width, y):
        x = 24
        for item in past:
            advance = max(180, layout.span(item.choice, "title") + 30)
            layout.rail(((x - 14, y), (x + advance + 30, y)), "taken")
            layout.card(x, y - 20, advance, 39)
            layout.label(item.choice, x + 12, y + 5, "title")
            x += advance + 42
        if past:
            layout.rail(((x - 14, y), (width + 24, y)), "taken")

    def _urmnm_canvas_main_interval(layout, span, start, end, y):
        fraction = (span.advanced or 0) / float(span.count or 1)
        at = start + (end - start) * fraction
        layout.interval(span, start, end, y, at=at)

    def _urmnm_canvas_link(layout, waiting, placed, start, point):
        if start in placed:
            x, y = placed[start]
            left, rail = point
            layout.rail(((left, rail), (left + 24, rail), (left + 24, y), (x, y)))
            layout.dot(x, y, "merge")
        else:
            waiting.setdefault(start, []).append(point)

    def _urmnm_canvas_regions(layout, plan, exits):
        waiting = python_dict()
        placed = python_dict()
        rows = python_list()
        for start, point in exits:
            waiting.setdefault(start, []).append(point)
        for region in plan.regions:
            incoming = waiting.pop(region.start, ())
            if not incoming:
                continue
            source_x, source_y = incoming[0]
            x = max(point[0] for point in incoming)
            y = source_y
            if len(incoming) > 1:
                y = sum(point[1] for point in incoming) / len(incoming)
            for left, rail in incoming:
                layout.rail(((left, rail), (x + 24, rail), (x + 24, y)))
            if len(incoming) > 1:
                layout.dot(x + 24, y, "merge")
            x += 24
            existing_end = placed.get(region.end)
            placed[region.start] = (x, y)
            span, fork = region.stretch, region.fork
            stretch_width = max(174, layout.span(_urmnm_canvas_quote(span.cue), "lines") + 24)
            end = x + (stretch_width if span.count or span.cue else 42)
            if existing_end is not None:
                # A shorter route can reach a fork already drawn on another lane.
                right, rail = existing_end
                layout.interval(span, x, end, y)
                layout.rail(((end, y), (end + 15, y), (end + 15, rail), (right, rail)))
                layout.dot(right, rail, "merge")
            elif fork is None:
                layout.interval(span, x, end, y)
                if region.next is not None:
                    _urmnm_canvas_link(layout, waiting, placed, region.next, (end, y))
                elif plan.replay and _urmnm_route_is_replay_end(span.last):
                    layout.label(u"End Replay", end + 12, y - 22, "context")
                elif span.open_end:
                    layout.stop(end, y)
                else:
                    layout.rail(((end, y), (end + 54, y)))
            else:
                # Sibling regions keep their own rails even if they arrive at
                # the same horizontal distance and both contain a tall fork.
                half_height = sum(max(75 if fork.kind == "If" else 142,
                                      _urmnm_canvas_arm_h(arm, fork.kind == "If") + 22)
                                  for arm in fork.arms) / 2.0
                low = max(_URMNM_WORLD_TOP + 30, y - half_height)
                for left, right, top, bottom in rows:
                    if left <= end + 42 and right >= x and top < low + 2 * half_height and bottom > low:
                        low = bottom + 24
                rail_y = max(y, low + half_height)
                if rail_y != y:
                    layout.rail(((x, y), (x, rail_y)))
                layout.interval(span, x, end, rail_y)
                for result in _urmnm_canvas_fork_steps(layout, fork, end, rail_y, key=len(rows) + 1):
                    if isinstance(result, _URMSGDone):
                        _fork_x, outgoing = result.result
                    else:
                        yield None
                rows.append((x, max([point[0] for _start, point in outgoing] + [end + 390]), rail_y - half_height, rail_y + half_height))
                placed[region.end] = (end, rail_y)
                for start, point in outgoing:
                    _urmnm_canvas_link(layout, waiting, placed, start, point)
            yield None
        # Unexpanded but known entries keep a local continuation rail.
        layout.frontier = tuple(point for points in waiting.values() for point in points)
        for points in waiting.values():
            for x, y in points:
                layout.rail(((x, y), (x + 110, y)))
            yield None

    def _urmnm_canvas_advances(amount):
        return u"%d dialogue advance%s" % (amount, "" if amount == 1 else "s")

    def _urmnm_canvas_stock_fork(fork, section):
        # Match native item ordinals, including menus with a nonselectable heading.
        if section is None or len(fork.arms) != len(section.offered):
            return fork
        proofs = python_dict((arm.index, arm) for arm in section.branches)
        arms = python_list()
        for arm, (index, status) in zip(fork.arms, section.offered):
            if arm.caption != _urmnm_route_caption(section.menu.items[index][0]):
                return fork
            proof = proofs.get(index)
            if proof is not None and proof.target is not None:
                link = (("target", u"Next choice", ("stock-arm", index)),
                        ("note", _urmnm_canvas_advances(proof.advances), None))
                arm = arm._replace(rows=arm.rows + (link,))
            if status == "unknown":
                arm = arm._replace(rows=((("note", u"Availability unknown", None),),) + arm.rows)
            arms.append(arm)
        return fork._replace(arms=tuple(arms))

    def _urmnm_canvas_section_steps(section, width, scale, visit=None):
        layout = _URMNMCanvasLayout(width, scale)
        native = section.menu
        proofs = python_dict((arm.index, arm) for arm in section.branches)
        historical = section.selected is not None
        labels = python_dict()
        card_w = 265
        for index, status in section.offered:
            title = (visit.captions[index] if visit is not None
                     else _urmnm_route_caption(native.items[index][0]))
            labels[index] = title
            card_w = max(card_w, layout.span(title, "title") + 26)
            yield None
        fork_x, card_x = 145, 180
        next_x = card_x + card_w + 140
        y = 140 if len(labels) > 1 else _URMNM_MAIN_Y
        rails = python_list()
        for index, status in section.offered:
            selected = section.selected == index
            proof = proofs.get(index)
            track = "taken" if selected else "ahead"
            available = status == "offered" or selected
            steps = proof.changes if proof is not None and proof.changes is not None else ()
            rows = python_list()
            if historical and available and (proof is None or proof.changes is None):
                rows.append((("note", u"Earlier effects unknown", None),))
            for name, known, old, new in steps:
                value = u"%s" % new
                label = _urmm_pretty(name)
                atoms = (("variable", label, name),)
                if known:
                    atoms += (("current", u"%s" % old, None), ("note", u"to", None))
                rows.append(atoms + (("set", value, None),))
            destination = _urmnm_route_node(proof.target) if proof is not None and proof.target is not None else None
            route = (u"Taken" if selected else (u"Offered then" if visit is not None else u"Ahead") if available
                     else u"Unavailable" if status == "disabled"
                     else u"Hidden" if status == "hidden" else u"Availability unknown")
            card_height = 66 + len(rows) * 24 + (24 if available else 0)
            w = max([card_w] + [layout.row_width(row) + 24 for row in rows])
            child_x = max(next_x, card_x + w + 140)
            if available:
                layout.rail(((fork_x, y), (card_x, y)), track)
            layout.card(card_x, y - 20, w, card_height)
            layout.label(labels[index], card_x + 12, y + 5, "title")
            layout.label(route, card_x + 12, y + 30, "met" if selected else "context" if available else "hidden")
            baseline = y + 54
            for row in rows:
                layout.row(row, card_x + 12, baseline)
                baseline += 24
            child_h = 0
            if destination is not None:
                next_title = u"Next recorded choice" if visit is not None else u"Next choice"
                layout.label(next_title, card_x + 12, baseline, "target", action=("focus", (child_x, y)))
                layout.anchors[("stock-child", index)] = (child_x, y)
                layout.rail(((card_x + w, y), (child_x, y)), track)
                layout.label(_urmnm_canvas_advances(proof.advances), card_x + w + 6, y - 15, "lines")
                words = python_list()
                for at, offered in proof.options:
                    caption = (visit.next_captions[at] if visit is not None
                               else _urmnm_route_caption(destination.items[at][0]))
                    if offered != "offered":
                        status_word = u"unavailable" if offered == "disabled" else u"hidden" if offered == "hidden" else u"availability unknown"
                        caption += u" (%s)" % status_word
                    words.append((caption, offered))
                    yield None
                child_w = max([215] + [layout.span(caption, "body") + 26 for caption, _ in words])
                child_h = 43 + 23 * len(words)
                layout.card(child_x, y - 20, child_w, child_h)
                layout.label(next_title if selected else u"Eligible answers", child_x + 12, y + 5, "title")
                for at, (caption, offered) in enumerate(words):
                    layout.label(caption, child_x + 12, y + 32 + 23 * at, "body" if offered == "offered" else "note")
                if selected and visit is None:
                    layout.here = (child_x, y)
            elif selected and visit is not None and visit.jump is not None:
                end = card_x + w + 100
                layout.rail(((card_x + w, y), (end, y)), "taken")
                layout.dot(end, y, "entry")
                layout.label(u"Route continued", card_x + 12, baseline, "note")
            elif available:
                layout.label(u"Continuation unknown", card_x + 12, baseline, "note")
                end = card_x + w + 54
                layout.rail(((card_x + w, y), (end, y)), "unknown")
                layout.dot(end, y, "unknown")
            if available:
                rails.append((y, selected))
            y += max(122, child_h + 38, card_height + 38)
            yield None
        if rails:
            center = (rails[0][0] + rails[-1][0]) / 2.0
            for rail, selected in sorted(rails, key=lambda item: item[1]):
                layout.rail(((fork_x, center), (fork_x, rail)), "taken" if selected else "ahead")
            layout.rail(((28, center), (fork_x, center)), "taken")
            if not historical:
                layout.here = (fork_x, center)
        for result in _urmnm_canvas_overview_steps(layout, width, scale):
            yield result

    def _urmnm_canvas_layout_steps(plan, width, scale, stock=None):
        layout = _URMNMCanvasLayout(width, scale)
        y = _URMNM_MAIN_Y
        offset = sum(max(180, layout.span(item.choice, "title") + 30) + 42
                     for item in plan.past)
        layout.origin = (offset, 0)
        _urmnm_canvas_history(layout, plan.past, offset, y)
        span, fork = plan.stretch, plan.fork
        if fork is not None and plan.at_fork and fork.kind == "Menu":
            fork = _urmnm_canvas_stock_fork(fork, stock)
        if fork is not None:
            start = offset + max(33, layout.span(_urmnm_canvas_quote(span.cue), "lines") / 2.0 + 10)
            fork_shift = max(0, start - offset - 122)
            for result in _urmnm_canvas_fork_steps(layout, fork, offset + fork_shift, y, True, span.cue):
                if isinstance(result, _URMSGDone):
                    finish, exits = result.result
                else:
                    yield None
            if plan.at_fork:
                layout.interval(span, offset + 24, finish, y, taken=True)
                layout.here = (finish, y)
            else:
                layout.rail(((offset + 24, y), (start, y)), "gap" if plan.gap else "taken")
                _urmnm_canvas_main_interval(layout, span, start, finish, y)
            for _step in _urmnm_canvas_regions(layout, plan, exits):
                yield None
        else:
            start = offset + max(92, layout.span(_urmnm_canvas_quote(span.cue), "lines") / 2.0 + 12)
            finish = start
            if not span.open_end or span.last is not span.first:
                finish += 568 if span.count and span.count >= 20 else 220
            layout.rail(((offset + 24, y), (start, y)), "gap" if plan.gap else "taken")
            _urmnm_canvas_main_interval(layout, span, start, finish, y)
            if plan.after_return is not None:
                layout.label(u"Return", finish, y + 28, "note", .5)
                for _step in _urmnm_canvas_regions(layout, plan, ((plan.after_return, (finish, y)),)):
                    yield None
            elif plan.replay and _urmnm_route_is_replay_end(span.last):
                layout.label(u"End Replay", finish + 12, y - 22, "context")
            elif span.open_end:
                layout.stop(finish, y)
        if plan.gap:
            layout.label(u"No earlier history", offset + 24, y - 21, "note")
        if plan.visit is not None and plan.visit > 1:
            layout.label(u"Visit %d" % plan.visit, offset + 93, y + 54, "visit", .5)
        for result in _urmnm_canvas_overview_steps(layout, width, scale):
            yield result

    def _urmnm_canvas_overview_steps(layout, width, scale):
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
            projected[points] = index, points, URMK_STORY_TRACKS[kind][0]
            yield None
        layout.overview_edges = tuple(sorted(projected.values()))
        yield _URMSGDone(layout)

    def _urmnm_canvas_mask(key, width, height, color, paint):
        cache = _urm_kept("story line masks", python_dict)
        mask = cache.get(key)
        if mask is None:
            if len(cache) >= 256:
                cache.clear()
            # Rasterize only this small reusable shape in native code. Keep
            # the RGB constant even at zero alpha so the edge stays clean.
            samples = 4
            ink = _urmk_rgba(color)
            pixels = renpy.display.pgrender.surface((width * samples, height * samples), True)
            pixels.fill(ink[:3] + (0,))
            paint(pixels, ink[:3] + (255,), samples)
            mask = renpy.display.scale.smoothscale(pixels, (width, height))
            if ink[3] != 255:
                # Apply the profile alpha to this small cached coverage mask.
                rgb, alpha = ink[:3], ink[3]
                for y in range(height):
                    for x in range(width):
                        covered = mask.get_at((x, y))[3]
                        mask.set_at((x, y), rgb + ((covered * alpha + 127) // 255,))
            cache[key] = mask
        return mask

    def _urmnm_canvas_corners(color, radius):
        cache = _urm_kept("story line corners", python_dict)
        key = color, radius
        corners = cache.get(key)
        if corners is None:
            if len(cache) >= 128:
                cache.clear()
            def paint(surface, ink, samples):
                r = radius * samples
                _urmnm_canvas_events.draw.circle(surface, ink, (r, r), r)
            corner = _urmnm_canvas_mask(("corner", color, radius), radius, radius, color, paint)
            flip = _urmnm_canvas_events.transform.flip
            corners = cache[key] = (corner, flip(corner, True, False),
                                     flip(corner, False, True), flip(corner, True, True))
        return corners

    def _urmnm_canvas_rect(render, color, radius, x, y, w, h, scale):
        # Clip the patch to the viewport, keeping the cached curved pixels
        # at their original positions. The straight spans need only fills.
        x, y = int(round(x)), int(round(y))
        width, height = max(1, int(round(w))), max(1, int(round(h)))
        frame_w, frame_h = render.get_size()
        left, top = max(0, x), max(0, y)
        crop_w = min(frame_w, x + width) - left
        crop_h = min(frame_h, y + height) - top
        if crop_w <= 0 or crop_h <= 0:
            return
        surface = renpy.display.pgrender.surface((crop_w, crop_h), True)
        x, y = x - left, y - top
        r = min(max(1, int(round(radius * scale))), width // 2, height // 2)
        ink = _urmk_rgba(color)
        if r:
            right, bottom = x + width - r, y + height - r
            bounds = surface.get_rect()
            for span in ((x + r, y, width - 2 * r, height),
                         (x, y + r, r, height - 2 * r), (right, y + r, r, height - 2 * r)):
                surface.fill(ink, bounds.clip(span))
            for corner, point in zip(_urmnm_canvas_corners(color, r),
                                     ((x, y), (right, y), (x, bottom), (right, bottom))):
                surface.blit(corner, point)
        else:
            surface.fill(ink, (x, y, width, height))
        renpy.display.render.mutated_surface(surface)
        render.blit(surface, (left, top))

    def _urmnm_canvas_disc(color, size, shape="circle", band=0):
        def paint(surface, ink, samples):
            draw = _urmnm_canvas_events.draw
            r = size * samples // 2
            if shape == "diamond":
                draw.polygon(surface, ink, ((r, 0), (2 * r, r), (r, 2 * r), (0, r)))
            else:
                draw.circle(surface, ink, (r, r), r)
                if band:
                    draw.circle(surface, ink[:3] + (0,), (r, r), r - band * samples)
        return _urmnm_canvas_mask((shape, color, size, band), size, size, color, paint)

    def _urmnm_canvas_rail(surface, color, width, a, b):
        left, right = sorted((int(round(a[0])), int(round(b[0]))))
        top, bottom = sorted((int(round(a[1])), int(round(b[1]))))
        pad = (width - 1) // 2
        if top == bottom:
            span = (left, top - pad, right - left + 1, width)
        else:
            span = (left - pad, top, width, bottom - top + 1)
        ink = _urmk_rgba(color)
        if not ink[3]:
            return
        bounds = surface.get_rect()
        if ink[3] < 255:
            # Blend once per rail. The caps overlap its straight span.
            patch_rect = bounds.clip((left - pad, top - pad, right - left + width, bottom - top + width))
            if not patch_rect.width or not patch_rect.height:
                return
            patch = renpy.display.pgrender.surface(patch_rect.size, True)
            x, y = patch_rect.topleft
            patch.fill(ink[:3] + (0,))
            patch.fill(ink, patch.get_rect().clip((span[0] - x, span[1] - y, span[2], span[3])))
            if width > 1:
                cap = _urmnm_canvas_disc(color, width)
                combine = _urmnm_canvas_events.BLEND_RGBA_MAX
                patch.blit(cap, (left - pad - x, top - pad - y), special_flags=combine)
                if left != right or top != bottom:
                    patch.blit(cap, (right - pad - x, bottom - pad - y), special_flags=combine)
            surface.blit(patch, patch_rect.topleft)
            return
        surface.fill(ink, bounds.clip(span))
        if width == 1:
            return
        cap = _urmnm_canvas_disc(color, width)
        surface.blit(cap, (left - pad, top - pad))
        if left != right or top != bottom:
            surface.blit(cap, (right - pad, bottom - pad))

    def _urmnm_canvas_stroke(surface, color, width, paths):
        # Short diagonal symbols only. Combine their segments into a single
        # mask so the rounded joins and crossings have one coverage value.
        points = tuple(point for path in paths for point in path)
        radius = width / 2.0
        pad = int(_urmk_math.ceil(radius))
        left = min(x for x, _y in points) - pad
        top = min(y for _x, y in points) - pad
        w = max(x for x, _y in points) - left + pad + 1
        h = max(y for _x, y in points) - top + pad + 1
        paths = tuple(tuple((x - left, y - top) for x, y in path) for path in paths)
        def paint(mask, ink, samples):
            draw = _urmnm_canvas_events.draw
            r = width * samples // 2
            for path in paths:
                centers = tuple((x * samples + samples // 2, y * samples + samples // 2) for x, y in path)
                for x0, y0 in centers:
                    draw.circle(mask, ink, (x0, y0), r)
                for (x0, y0), (x1, y1) in zip(centers, centers[1:]):
                    dx, dy = x1 - x0, y1 - y0
                    length = _urmk_math.hypot(dx, dy)
                    if length:
                        nx, ny = int(round(-dy * r / length)), int(round(dx * r / length))
                        draw.polygon(mask, ink, ((x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                                                (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)))
        mask = _urmnm_canvas_mask(("stroke", color, width, paths), w, h, color, paint)
        surface.blit(mask, (left, top))

    class _URMNMCanvas(renpy.Displayable):
        def __init__(self, plan, plain, anchor, initial=None):
            super(_URMNMCanvas, self).__init__()
            self.plain = plain
            self.ground = urmk_colour("surface-2" if plain else "glass")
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
            self.stock = self.previous = None
            self.taken = None
            self.inspecting = False
            self.live_layout = None
            self.home_pose = None
            self.scale = min(config.screen_width / 800.0, config.screen_height / 600.0)
            self.view_w = config.screen_width / self.scale
            self.view_h = config.screen_height / self.scale
            if initial is None:
                initial = _urmsg_drain(_urmnm_canvas_layout_steps(plan, self.view_w, self.scale))
            self.set_plan(plan, initial)

        def set_plan(self, plan, layout):
            old = self.live_layout
            self.plan, self.live_layout = plan, layout
            self.refreshing = False
            if self.inspecting:
                return
            dx = layout.origin[0] - old.origin[0] if old is not None else layout.origin[0]
            self.map = layout
            if self.target_key is not None:
                self.target = layout.anchors.get(self.target_key)
                if self.target is None:
                    self.back()
            x, y, zoom = self.pose
            self.move(x + dx, y, zoom)

        def show_section(self, section, child=None, visit=None):
            if section is None:
                return
            if not self.inspecting:
                here = self.live_layout.here
                x, y = self.world(here) if here is not None else (-1, -1)
                self.home_pose = (self.pose if 0 <= x < self.view_w*self.scale
                                  and 0 <= y < (self.view_h-_URMNM_WORLD_TOP-self.foot())*self.scale
                                  else (self.live_layout.origin[0], 0, 1))
            self.saved = self.target = self.target_key = None
            self.inspecting = True
            self.press = self.pointed = None
            self.hits = ()
            steps = _urmnm_canvas_section_steps(section, self.view_w, self.scale, visit)
            stamp = self.stamp
            def paint():
                for result in steps:
                    if isinstance(result, _URMSGDone):
                        if self.inspecting and self.stamp == stamp and _urmnm_canvas_active() is self:
                            self.map = result.result
                            point = self.map.anchors.get(("stock-child", child))
                            if point is None:
                                self.move(0, 0, 1)
                            else:
                                self.move(point[0] - self.view_w / 3, point[1] - _URMNM_MAIN_Y, 1)
                        break
                    yield None
                yield _URMWorkDone()
            _urm_work_slices("story choice inspection", paint, None, True)

        def return_here(self):
            was_open = self.taken is not None
            self.close_taken()
            _urm_work_cancel("story choice inspection")
            self.inspecting = False
            self.map = self.live_layout
            self.saved = self.target = self.target_key = self.pointed = self.press = None
            self.hits = ()
            pose, self.home_pose = self.home_pose, None
            self.move(*(pose or (self.map.origin[0], self.map.origin[1], 1)))
            if was_open:
                renpy.restart_interaction()

        def toggle_taken(self):
            if self.taken is None:
                self.press = self.pointed = None
                self.taken = _URMNMVisitStrip(self)
                self.taken.read()
            else:
                self.close_taken()
            self.move(*self.pose)
            renpy.restart_interaction()

        def close_taken(self):
            if self.taken is not None:
                self.taken = None
                _urm_work_cancel(_URMNM_TAKEN_SCAN)
                _urm_work_cancel(_URMNM_TAKEN_INSPECT)

        def limits(self, zoom):
            shown = self.view_h - self.foot() + _URMNM_WORLD_FOOT
            return (max(0, self.map.width - self.view_w / zoom),
                    max(0, self.map.height - shown / zoom))

        def foot(self):
            return _URMNM_WORLD_FOOT + (_URMNM_VISIT_STRIP_HEIGHT if self.taken is not None else 0)

        def move(self, x, y, zoom):
            xmax, ymax = self.limits(zoom)
            self.pose = (max(0, min(x, xmax)), max(0, min(y, ymax)), zoom)
            renpy.redraw(self, 0)
            _urmnm_canvas_resume(self)

        def near_frontier(self):
            # Read another neighborhood after the player pans near the edge
            # of data. Faraway branches occupy no worker slices while idle.
            room = min(self.view_w, self.view_h) * self.scale / 2
            return _urm_builtins.any(self.near(point, point, room) for point in self.map.frontier)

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
                    (self.view_h - _URMNM_WORLD_TOP - self.foot()) * self.scale + pad)

        def edge(self, surface, a, b, kind, scale, origin, bounds):
            left, top = origin
            w, h = bounds
            x0, y0 = a[0] * scale - left, a[1] * scale - top
            x1, y1 = b[0] * scale - left, b[1] * scale - top
            ink, thick = URMK_STORY_TRACKS[kind]
            width = max(1, int(round(thick * scale)))
            if (max(x0, x1) < -width or min(x0, x1) > w + width or
                    max(y0, y1) < -width or min(y0, y1) > h + width):
                return
            if kind in ("gap", "taken"):
                _urmnm_canvas_rail(surface, ink, width, (x0, y0), (x1, y1))
                return
            horizontal = y0 == y1
            low, high = sorted((x0, x1) if horizontal else (y0, y1))
            step = max(3., URMK_STORY_STROKES["dash-step"] * scale)
            limit = w if horizontal else h
            start = low + max(0, int((-width - low) / step)) * step
            while start <= min(high, limit + width):
                stop = min(start + URMK_STORY_STROKES["dash-length"] * scale, high)
                if horizontal:
                    a, b = (start, y0), (stop, y0)
                else:
                    a, b = (x0, start), (x0, stop)
                _urmnm_canvas_rail(surface, ink, width, a, b)
                start += step

        def mark(self, surface, kind, x, y, scale):
            x, y = int(round(x)), int(round(y))
            layers = URMK_STORY_MARKS.get(kind, URMK_STORY_MARKS["end"])
            shape = "diamond" if kind == "check" else "circle"
            band = max(1, int(round(URMK_STORY_STROKES["focus"] * self.scale))) if kind == "focus" else 0
            for color, radius in layers:
                r = max(1, int(round(radius * scale)))
                surface.blit(_urmnm_canvas_disc(color, 2 * r + 1, shape, band), (x - r, y - r))

        def figure(self, render, surface, values):
            kind, x, y = values[:3]
            scale = self.scale * self.pose[2]
            if kind == "card":
                w, h, muted = values[3:]
                muted = muted and not self.refreshing
                if not self.near((x, y), (x + w, y + h), 2):
                    return
                x, y = self.world((x, y))
                w, h = w * scale, h * scale
                border = URMK_STORY_STROKES["forecast-card" if muted else "card"]
                edge = max(1, int(round(border * scale)))
                x, y, w, h = (int(round(value)) for value in (x, y, w, h))
                radius = URMK_STORY_RADII["card"]
                rim = urmk_colour("story-forecast-rim" if muted else "story-card-rim")
                _urmnm_canvas_rect(render, rim, radius, x, y, w, h, scale)
                _urmnm_canvas_rect(render, urmk_colour("story-card-fill"), radius - border, x + edge, y + edge,
                                    w - 2 * edge, h - 2 * edge, scale)
            elif self.near((x, y), (x, y), 18 * scale):
                left, top = self.world((x, y))
                self.mark(surface, kind, left, top, scale)

        def word(self, render, words, x, y, role, scale, st, at, pointed=False):
            word, w, h, baseline = _urmnm_canvas_font(words, role, scale, pointed)
            fill = URMK_STORY_TEXT[role][1]
            pad = 0
            if fill:
                is_lines = role in ("lines", "lines-key")
                key = role == "lines-key"
                pad = scale * (4 if key else 5 if is_lines else 6)
                extra = scale * (8 if key else 9 if is_lines else 12)
                top = y - scale * (12 if key else 13 if is_lines else 15)
                height = scale * (17 if key else 18 if is_lines else 21)
                _urmnm_canvas_rect(render, fill, URMK_STORY_RADII["line-chip" if is_lines else "chip"], x, top,
                                    w + extra, height, scale)
            render.blit(renpy.render(word, max(1, int(w)), max(1, int(h)), st, at),
                        (int(round(x + pad)), int(round(y - baseline))))
            return w + pad * 2

        def legend(self, root, surface, st, at):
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
            _urmnm_canvas_rect(root, urmk_colour("story-legend-rim"), URMK_STORY_RADII["legend-outer"], ox*scale, y*scale, (x-ox+12)*scale, 40*scale, scale)
            _urmnm_canvas_rect(root, urmk_colour("story-legend-fill"), URMK_STORY_RADII["legend-inner"], (ox+1)*scale, (y+1)*scale, (x-ox+10)*scale, 38*scale, scale)
            for left, inset, advance, mark, words, role in slots:
                x, base = left * scale, (y + 26) * scale
                line_y = int(round((y + 22) * scale))
                if mark in ("taken", "ahead"):
                    col, thick = URMK_STORY_TRACKS[mark]
                    width = max(1, int(round(thick * scale)))
                    for start in ((0,) if mark == "taken" else (0, 10)):
                        end = start + (15 if mark == "taken" else 6)
                        _urmnm_canvas_rail(surface, col, width, (x + start*scale, line_y),
                                           (x + end*scale, line_y))
                    if mark == "taken":
                        radius = max(1, int(round(3 * scale)))
                        center = int(round(x + 8 * scale))
                        surface.blit(_urmnm_canvas_disc(col, 2 * radius + 1),
                                     (center - radius, line_y - radius))
                elif mark in ("here", "check", "unknown"):
                    self.mark(surface, mark, x + (8 if mark == "here" else 6)*scale, line_y,
                              scale * (.96 if mark == "here" else .65 if mark == "check" else 1.))
                elif mark == "card":
                    _urmnm_canvas_rect(root, urmk_colour("story-card-rim"), URMK_STORY_RADII["legend-card-outer"], x, line_y - 6*scale, 13*scale, 12*scale, scale)
                    _urmnm_canvas_rect(root, urmk_colour("story-card-fill"), URMK_STORY_RADII["legend-card-inner"], x+scale, line_y - 5*scale, 11*scale, 10*scale, scale)
                elif mark == "forecast":
                    w = (advance - 5) * scale
                    _urmnm_canvas_rect(root, urmk_colour("story-forecast-rim"), URMK_STORY_RADII["legend-forecast-outer"], x - 5*scale, base - 14*scale, w, 21*scale, scale)
                    _urmnm_canvas_rect(root, urmk_colour("story-card-fill"), URMK_STORY_RADII["legend-forecast-inner"], x - 3*scale, base - 12*scale, w - 4*scale, 17*scale, scale)
                self.word(root, words, x + inset*scale, base, role, scale, st, at)

        def overview(self, root, canvas):
            scale = self.scale
            left, top = self.view_w - 147, self.view_h - 48
            x, y, zoom = self.pose
            wi, hi = self.map.width, self.map.height - _URMNM_WORLD_TOP
            vx, vy = 122. / wi, 25. / hi
            _urmnm_canvas_rect(root, urmk_colour("story-overview-rim"), URMK_STORY_RADII["overview-outer"], left*scale, top*scale, 135*scale, 32*scale, scale)
            _urmnm_canvas_rect(root, urmk_colour("story-overview-fill"), URMK_STORY_RADII["overview-inner"], (left+1)*scale, (top+1)*scale, 133*scale, 30*scale, scale)
            for _index, (p, q), ink in self.map.overview_edges:
                canvas.line(ink, p, q, URMK_STORY_STROKES["overview"])
            box = ((left + 6 + x*vx)*scale, (top + 3 + y*vy)*scale,
                   self.view_w*vx*scale/zoom, (self.view_h - _URMNM_WORLD_TOP - self.foot())*vy*scale/zoom)
            canvas.rect(urmk_colour("story-overview-position"), tuple(int(round(v)) for v in box),
                        URMK_STORY_STROKES["overview-position"])
            track = (self.view_h - 6) * scale
            thumb = self.view_w / zoom * vx * self.view_w / 122.
            thumb_x = x * self.view_w / wi
            _urmnm_canvas_rect(root, urmk_colour("story-scroll-track"), URMK_STORY_RADII["scrollbar"], 0, track, self.view_w*scale, 6*scale, scale)
            _urmnm_canvas_rect(root, urmk_colour("story-scroll-thumb"), URMK_STORY_RADII["scrollbar"], thumb_x*scale, track, thumb*scale, 6*scale, scale)

        def per_interact(self):
            ground = urmk_colour("surface-2" if self.plain else "glass")
            if ground != self.ground:
                self.ground = ground
                renpy.redraw(self, 0)

        def render(self, width, height, st, at):
            scale = self.scale
            width, height = config.screen_width, config.screen_height
            root = renpy.Render(width, height)
            ground = Solid(self.ground)
            root.blit(renpy.render(ground, width, height, st, at), (0, 0))
            wx = int(round(_URMNM_WORLD_TOP*scale))
            world_h = height - wx - int(round(self.foot()*scale))
            world = renpy.Render(width, world_h)
            surface = world.canvas().get_surface()
            x, y, zoom = self.pose
            zoom_scale = scale * zoom
            origin = x * zoom_scale, y * zoom_scale + _URMNM_WORLD_TOP * scale
            for a, b, kind in self.map.edges:
                self.edge(surface, a, b, kind, zoom_scale, origin, (width, world_h))
            for shape in self.map.figures:
                self.figure(world, surface, shape)
            hits = python_list()
            for words, x, y, w, role, action in self.map.labels:
                if self.refreshing and role in (
                        "current", "met", "unmet", "hidden", "loss", "gain", "set", "arrow"):
                    continue
                if not self.near((x, y - 25), (x + w, y + 7)):
                    continue
                px, py = self.world((x, y))
                if role == "arrow":
                    rise = max(1, int(round(3*zoom_scale)))
                    left = int(round(px))
                    right = left + max(2, int(round(13*zoom_scale)) - 1)
                    y = int(round(py - 4*zoom_scale))
                    color = URMK_STORY_TEXT[role][0]
                    _urmnm_canvas_stroke(surface, color, max(1, int(round(URMK_STORY_STROKES["arrow"] * zoom_scale))),
                        (((left, y), (right, y)),
                         ((right - rise, y - rise), (right, y), (right - rise, y + rise))))
                    continue
                word_w = self.word(world, words, px, py, role, zoom_scale, st, at,
                                   action is not None and action == self.pointed)
                if action:
                    hits.append((action, px, max(wx, py - 18*zoom_scale + wx),
                                 word_w, min(25*zoom_scale, world_h - py + 18*zoom_scale)))
            if self.map.here:
                self.figure(world, surface, ("here",) + self.map.here)
            if self.target:
                self.figure(world, surface, ("focus",) + self.target)
            root.blit(world.subsurface((0, 0, width, world_h)), (0, wx))

            overlay = renpy.Render(width, height)
            chrome = overlay.canvas()
            surface = chrome.get_surface()
            line_width = max(1, int(round(URMK_STORY_STROKES["icon"] * scale)))
            story_icon = tuple((int(round(x * scale)), int(round(y * scale)))
                               for x, y in ((15, 24), (19, 20), (23, 22), (30, 15)))
            _urmnm_canvas_stroke(surface, urmk_colour("story-icon"), line_width, (story_icon,))
            self.word(root, URMK_STORY_WORDS, 38*scale, 28*scale, "header", scale, st, at)
            context = u"Replay" if self.plan.replay else u"Main play"
            if self.plan.note:
                context += u" \u00b7 " + self.plan.note
            self.word(root, context, 149*scale, 27*scale,
                      "context", scale, st, at)
            go_here = self.inspecting or self.taken is not None
            slot = go_here or self.previous is not None
            slot_width = max(132, self.map.span(u"\u2039  Previous choice", "context") + 22)
            slot_left = self.view_w - 68 - slot_width
            taken_width = max(56, self.map.span(u"Taken", "label") + 22)
            taken_left = slot_left - taken_width - 8
            self.header_button(root, hits, ("taken", None), u"Taken", "label", taken_left, taken_width, st, at)
            if slot:
                hit = ("here", None) if go_here else ("previous-choice", None)
                words = u"Here  \u203a" if go_here else u"\u2039  Previous choice"
                role = "visit" if go_here else "label"
                self.header_button(root, hits, hit, words, role, slot_left, slot_width, st, at)
            if self.saved is not None:
                words = u"\u2039  Back to map"
                label_width = max(121, self.map.span(words, "context") + 18)
                left = taken_left - label_width - 8
                _urmnm_canvas_rect(root, urmk_colour("story-back-rim"), URMK_STORY_RADII["back-outer"], left*scale, 12*scale,
                                    label_width*scale, 31*scale, scale)
                _urmnm_canvas_rect(root, urmk_colour("story-back-fill"), URMK_STORY_RADII["back-inner"], (left+1)*scale, 13*scale,
                                    (label_width-2)*scale, 29*scale, scale)
                self.word(root, words, (left+9)*scale, 33*scale, "context", scale, st, at,
                          self.pointed == ("back", None))
                hits.append((("back", None), left*scale, 12*scale, label_width*scale, 31*scale))
            left = self.view_w - 37
            _urmnm_canvas_rect(root, urmk_colour("story-close-rim"), URMK_STORY_RADII["close-outer"], left*scale, 8*scale, 26*scale, 24*scale, scale)
            _urmnm_canvas_rect(root, urmk_colour("story-close-fill"), URMK_STORY_RADII["close-inner"], (left+1)*scale, 9*scale, 24*scale, 22*scale, scale)
            radius = 5 * scale
            x, y = (left + 13)*scale, 20*scale
            color = urmk_colour("story-close-hover" if self.pointed == ("close", None) else "story-close-ink")
            x0, x1 = int(round(x - radius)), int(round(x + radius))
            y0, y1 = int(round(y - radius)), int(round(y + radius))
            _urmnm_canvas_stroke(surface, color, line_width, (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0))))
            hits.append((("close", None), left*scale, 8*scale, 26*scale, 24*scale))
            self.legend(root, surface, st, at)
            self.overview(root, chrome)
            root.blit(overlay, (0, 0))
            self.hits = tuple(hits)
            return root

        def header_button(self, root, hits, hit, words, role, left, width, st, at):
            scale = self.scale
            here = hit[0] == "here"
            rim = URMK_STORY_MARKS["here"][0][0] if here else urmk_colour("story-back-rim")
            fill = URMK_STORY_MARKS["here"][1][0] if here else urmk_colour("story-back-fill")
            _urmnm_canvas_rect(root, rim, URMK_STORY_RADII["back-outer"], left*scale, 7*scale, width*scale, 31*scale, scale)
            _urmnm_canvas_rect(root, fill, URMK_STORY_RADII["back-inner"], (left+1)*scale, 8*scale,
                                (width-2)*scale, 29*scale, scale)
            word_x = left + (width - self.map.span(words, role)) / 2
            self.word(root, words, word_x*scale, 27*scale, role, scale, st, at, self.pointed == hit)
            hits.append((hit, left*scale, 7*scale, width*scale, 31*scale))

        def action(self, hit):
            if hit is None:
                return
            what, value = hit
            if what == "focus":
                self.lookup(value)
            elif what == "variable":
                urmnm_open_value(value)
            elif what == "stock-arm":
                self.show_section(self.stock, value)
            elif what == "previous-choice":
                self.show_section(self.previous)
            elif what == "here":
                self.return_here()
            elif what == "taken":
                self.toggle_taken()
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
                if self.taken is not None:
                    if key == e.K_ESCAPE:
                        if self.taken.finding:
                            self.taken.toggle_find()
                        else:
                            self.toggle_taken()
                        raise renpy.IgnoreEvent()
                    if self.taken.finding:
                        return None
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
                        elif _URMNM_WORLD_TOP*self.scale <= py < (self.view_h-self.foot())*self.scale:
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

    def _urmnm_canvas_key(anchor, stamp, hidden, offered):
        return (anchor, stamp, hidden, offered, config.screen_width, config.screen_height,
                urmk_look.text, renpy.game.preferences.language)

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

    def _urmnm_canvas_job(width, scale, current, caller, receipts, hidden, replay, stock=None):
        for result in _urmnm_route_plan_steps(current, caller, receipts, hidden, replay):
            if isinstance(result, _URMSGDone):
                plan = result.result
                for paint in _urmnm_canvas_layout_steps(plan, width, scale, stock):
                    if isinstance(paint, _URMSGDone):
                        yield _URMSGDone((plan, paint.result))
                    else:
                        yield None
            else:
                yield None

    def _urmnm_canvas_release():
        pending = _urmnm_canvas_state().pop("pending", None)
        if pending is not None:
            pending["steps"].close()
            pending.clear()

    def _urmnm_canvas_slice(pending):
        stop = _urmnm_canvas_clock() + .004
        for result in pending["steps"]:
            if isinstance(result, _URMSGDone):
                view = _urmnm_canvas_active()
                if view is not None and pending["stamp"] == view.stamp == _urm_store_stamp():
                    view.set_plan(*result.result)
                    if view.plan.more and view.live_layout.frontier and (view.inspecting or not view.near_frontier()):
                        pending["paused"] = True
                        yield _URMWorkDone()
                        return
            if _urmnm_canvas_clock() >= stop:
                yield _URM_WORK_WAIT
                stop = _urmnm_canvas_clock() + .004
            else:
                yield None
        yield _URMWorkDone()

    def _urmnm_canvas_done(pending):
        if pending is _urmnm_canvas_state().get("pending") and not pending.get("paused"):
            view = _urmnm_canvas_active()
            if view is not None and not view.refreshing and pending["stamp"] == view.stamp == _urm_store_stamp():
                _urmnm_canvas_state()["warm"] = (pending["key"], view.plan, view.live_layout)
            _urmnm_canvas_release()

    def _urmnm_canvas_continue(pending):
        pending["paused"] = False
        _urm_work_slices("story line", lambda: _urmnm_canvas_slice(pending),
                         lambda _unused: _urmnm_canvas_done(pending), True)

    def _urmnm_canvas_resume(view):
        pending = _urmnm_canvas_state().get("pending")
        if pending and pending.get("paused") and pending["stamp"] == view.stamp and view.near_frontier():
            _urmnm_canvas_continue(pending)

    def _urmnm_canvas_read(view, current, caller, receipts, hidden, replay, stamp, offered=None):
        _urm_work_cancel("story line")
        _urmnm_canvas_release()
        view.stamp = stamp
        if offered is None:
            offered = () if replay else _urmnm_route_stock_options(current)
        key = _urmnm_canvas_key(view.anchor, stamp, hidden, offered)
        view.refreshing = True
        if view.inspecting:
            view.return_here()
        else:
            view.close_taken()
        view.stock = _urmnm_stock_section(current, caller, offered=offered)
        view.previous = _urmnm_stock_section(current, caller, True, offered) if view.stock else None
        steps = _urmnm_canvas_job(view.view_w, view.scale, current, caller, receipts, hidden, replay, view.stock)
        stop = _urmnm_canvas_clock() + .0035
        for result in steps:
            if isinstance(result, _URMSGDone):
                view.set_plan(*result.result)
            if _urmnm_canvas_clock() >= stop:
                break
        else:
            _urmnm_canvas_state()["warm"] = (key, view.plan, view.map)
            return
        renpy.redraw(view, 0)
        pending = python_dict(steps=steps, stamp=stamp, key=key)
        _urmnm_canvas_state()["pending"] = pending
        _urmnm_canvas_continue(pending)

    def _urmnm_canvas_open(offered=None):
        current, caller, receipts = _urmnm_route_live()
        if current is None or (type(current).__name__ != "Menu" and not _urmnm_route_say(current)):
            return False
        context = renpy.game.context()
        replay = bool(store._in_replay)
        hidden = tuple(_urmn_hidden(current)) if type(current).__name__ == "Menu" else ()
        plain = not bool(context.scene_lists.layers.get("master"))
        cue = _urmnm_route_cue(_urmnm_route_local(current))
        stretch = _URMNMRouteStretch(None, cue, None, current, current, False)
        anchor = _urmnm_route_owner(), current.name, caller
        stamp = _urm_store_stamp()
        warm = _urmnm_canvas_state().get("warm")
        if offered is None:
            offered = () if replay else _urmnm_route_stock_options(current)
        if warm is not None and warm[0] == _urmnm_canvas_key(anchor, stamp, hidden, offered):
            view = _URMNMCanvas(warm[1], plain, anchor, warm[2])
            view.stock = _urmnm_stock_section(current, caller, offered=offered)
            view.previous = _urmnm_stock_section(current, caller, True, offered) if view.stock else None
            view.stamp = stamp
            _urmnm_canvas_state()["view"] = view
            return True
        view = _URMNMCanvas(_URMNMRoutePlan(stretch, None, False, replay, None,
                                           not receipts, _urmnm_route_context_note(current, caller), (), (), False, None),
                            plain, anchor)
        _urmnm_canvas_state()["view"] = view
        _urmnm_canvas_read(view, current, caller, receipts, hidden, replay, stamp, offered)
        return True

    def _urmnm_canvas_close():
        _urm_work_cancel("story choice inspection")
        view = _urmnm_canvas_state().get("view")
        if view is not None:
            view.close_taken()
        _urmnm_canvas_release()
        _urmnm_canvas_state().pop("view", None)
