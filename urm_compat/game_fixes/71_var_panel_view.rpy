    # ------------------------------------------------------------------
    # The panel: what the variable sheet is drawn from
    # ------------------------------------------------------------------
    #
    # urm_panel(name) reads the script once per name, value and position
    # and hands the sheet (74_var_window, layout C) its rungs, its story
    # line, the choice on screen and one verdict. The long text of the
    # first panel (answer paragraphs, warnings, three tabs) went with it.

    class _URMPanel(python_object):
        def __init__(self, name):
            self.name = name
            self.state = "ready"
            self.pct = None
            self.message = None
            self.deps = None
            self.mode = None
            # The window (74_var_window): rungs, story line, choice on
            # screen, one verdict as (words, tone).
            self.win_rungs = python_list()
            self.check_sources = python_dict()
            self.write_sources = python_dict()
            self.win_story = python_list()
            self.win_now = python_list()
            self.win_verdict = None

    def _urmp_mode(index, name, now):
        reads = index.reads.get(name) or ()
        boolish = 0
        nums = 0
        texts = 0
        for _s, op, lit in reads:
            if op in ("truthy", "falsy") or lit is True or lit is False:
                boolish += 1
            elif _urm_isnum(lit):
                nums += 1
            elif isinstance(lit, _urmi_text) and op in ("==", "!="):
                texts += 1
        total = max(len(reads), 1)
        if isinstance(now, bool):
            return "bool"
        if (now is _URMP_UNK or now in (0, 1)) and boolish * 10 > total * 6 and not nums:
            return "bool"
        if _urm_isnum(now) or (now is _URMP_UNK and nums >= texts and nums):
            return "number"
        if isinstance(now, _urmi_text) or (now is _URMP_UNK and texts):
            return "value"
        return "generic"

    class _URMPTextOption(python_object):
        __slots__ = ("words", "value", "count", "node", "slot")

        def __init__(self, words, value, node, slot):
            self.words, self.value, self.count = words, value, 0
            self.node, self.slot = node, slot


    class _URMPTextCursor(python_object):
        __slots__ = ("index", "name", "cur", "simple", "rows", "more", "count", "source", "check", "grid", "grid_key", "story", "detail", "detail_key")

        def __init__(self, index, name, cur):
            literal = r"(?:[uUbB])?(?:'[^'\\]*(?:\\.[^'\\]*)*'|\"[^\"\\]*(?:\\.[^\"\\]*)*\")"
            target = _urmp_re.escape(name)
            self.simple = _urmp_re.compile(r"\A\s*(?:" + target + r"\s*==\s*" + literal +
                                           r"|" + literal + r"\s*==\s*" + target + r")\s*\Z")
            self.index, self.name, self.cur = index, name, cur
            self.rows, self.more, self.count = python_list(), True, 0
            self.source, self.check = None, None
            self.grid, self.grid_key = python_list(), None
            self.story, self.detail, self.detail_key = None, None, None

        def read(self, limit):
            # Read the native occurrences in order. Only the visible distinct
            # requirements get a row. Re-scan on a later scroll to count its rows.
            visible, rows = python_dict(), python_list()
            locations = python_dict()
            total, more = 0, False
            ast = renpy.ast
            for site, op, value in self.index.reads.get(self.name) or ():
                yield
                if op != "==" or not isinstance(value, _urmi_text):
                    return
                node = self.index.nodes.get(site[2])
                if not isinstance(node, ast.If):
                    return
                lines = locations.get(site[0])
                if lines is None:
                    lines = python_set()
                    locations[site[0]] = lines
                if site[1] in lines:
                    continue
                lines.add(site[1])
                count = 0
                for slot, (cond, _block) in enumerate(node.entries):
                    if not cond or cond.strip() == "True":
                        continue
                    facts = self.index._condition(cond)
                    for kind, a, b, literal in facts:
                        candidate = b == self.name if kind == "token" else kind != "call" and a == self.name
                        if not candidate:
                            continue
                        if kind != "cmp" or b != "==" or not isinstance(literal, _urmi_text) or not self.simple.match(cond):
                            return
                        count += 1
                        total += 1
                        words = _urmp_text_words(literal)
                        option = visible.get(words)
                        if option is None:
                            if len(rows) >= limit:
                                more = True
                                continue
                            option = _URMPTextOption(words, literal, node, slot)
                            rows.append(option)
                            visible[words] = option
                        option.count += 1
                if not count:
                    return
            self.rows, self.more, self.count = rows, more, total
            yield True

        def exact(self, source):
            if self.source == source:
                return self.check
            if not source or len(source) != 6 or source[0] != "check":
                return None
            key, slot = source[1], source[4]
            try:
                node = renpy.game.script.lookup(key)
            except Exception:
                return None
            if not isinstance(node, renpy.ast.If) or not isinstance(slot, int) or not 0 <= slot < len(node.entries):
                return None
            cond, _block = node.entries[slot]
            if not self.simple.match(cond) or not _urmp_index_mentions(self.index, cond, self.name):
                return None
            if source != _urm_value_source("check", node, slot, cond):
                return None
            row = _urmp_if_row(self.index, node, slot)
            row.summary = _urmp_summary(row.block, python_list((_URMP_BRANCH_CAP,)))
            row.weight = _urmp_weight(row.summary, self.index, python_list((_URMP_BRANCH_CAP,)))
            self.source, self.check = source, (None, row)
            return self.check


        def write(self, source):
            if not source or len(source) != 6 or source[0] != "write":
                return None
            for site, op, value, _words in self.index.writes.get(self.name) or ():
                if site[0] != source[2] or site[1] != source[3]:
                    continue
                write = _urmp_write_at(self.index, site, op, value)
                if write.source == source and write.menu is not None:
                    return (_urmp_plain(write.option, 50), _urmp_chip(write)[0])
            return None


    def _urmp_index_mentions(index, cond, name):
        for kind, a, b, _literal in index._condition(cond):
            if (b == name if kind == "token" else kind != "call" and a == name):
                return True
        return False



    def _urmp_text_words(literal):
        return _urmp_opwords("==", literal)[0].split(u" (with ", 1)[0]

    def urm_panel(name, defer=False):
        """Everything the variable panel draws, cached per name, value and position."""

        state, pct = urm_index_status()
        if state != "ready":
            p = _URMPanel(name)
            p.state = state
            p.pct = pct
            if state == "building":
                p.message = "Reading the game's script... %s%%. This fills in when it's done." % (pct or 0)
                if defer:
                    _urmp_wait_index()
            elif state == "failed":
                p.message = "Couldn't read the game's script, so this can't show what %s does." % name
            else:
                p.message = None
            return p

        index = _urmi_index()
        now = _urmp_value(name)
        cur = _urmp_current(index)
        try:
            lang = _preferences.language
        except Exception:
            lang = None
        try:
            shown = repr(now)[:120]
        except Exception:
            shown = "?"
        key = (id(index), index.finished_at, name, shown, cur[0] if cur else None, lang)
        cache = _urmp_bucket("panels")
        found = cache.get(key)
        if found is not None and _urmp_deps_hold(found.deps):
            return found
        build = lambda: _urmp_panel_steps(index, name, now, cur, cache, key)
        if not defer:
            for step in build():
                if step is not None:
                    return step
        else:
            pending = _urmp_bucket("pending")
            if pending.get("key") != key or _urm_work_state("variable panel") not in ("waiting", "running"):
                pending["key"] = key

                def work():
                    for step in build():
                        if step is not None:
                            yield _URMWorkDone(step)
                            return
                        yield

                _urm_work_slices("variable panel", work, _urmp_panel_repaint, first=True)
            p = _URMPanel(name)
            p.state = "building"
            p.message = u"Reading story checks\u2026"
            return p

    def _urmp_panel_repaint(_result):
        try:
            if renpy.game.interface is not None:
                renpy.restart_interaction()
        except Exception:
            pass

    def _urmp_wait_index():
        if _urm_work_state("variable panel index") in ("waiting", "running"):
            return

        def work():
            while urm_index_status()[0] == "building":
                yield _URM_WORK_WAIT
            yield _URMWorkDone()

        _urm_work_slices("variable panel index", work, _urmp_panel_repaint)

    def urmi_panel_busy():
        return _urm_builtins.any(_urm_work_state(job) in ("waiting", "running")
                   for job in ("variable panel", "variable panel index", "variable panel text rows",
                               "variable panel story"))

    def _urmp_panel_steps(index, name, now, cur, cache, key):
        # A suspended build must never leave its dependencies in another
        # reader's scope. Reattach its local caches only for each slice.
        st = _urmp_state()
        local = python_dict((part, python_dict()) for part in ("req", "speakers", "deps"))
        steps = _urmp_compose(index, name, now, cur)
        try:
            while True:
                previous = python_dict((part, st.get(part)) for part in local)
                st.update(local)
                try:
                    p = next(steps)
                finally:
                    st.update(previous)
                    # Most callers use these buckets outside a build.
                    for part in ("req", "speakers"):
                        if st[part] is None:
                            st.pop(part)
                if p is not None:
                    p.deps = local["deps"]
                    break
                yield
        except Exception:
            p = _URMPanel(name)
            p.state = "failed"
            p.message = u"Story checks unavailable"
            import traceback
            traceback.print_exc()
        if len(cache) >= 8:
            cache.clear()
        cache[key] = p
        yield p

    def _urmp_deps_hold(deps):
        """The values a cached panel was worked out from are still the same."""

        if not deps:
            return True
        for dep, value in deps.items():
            current = _urmp_value(dep)
            if current is _URMP_UNK or type(current) is not type(value) or current != value:
                return False
        return True

    def _urmp_compose(index, name, now, cur):
        p = _URMPanel(name)
        budget = python_list()
        budget.append(_URMP_NODE_BUDGET)
        seen = _URMPSeen()
        mode = _urmp_mode(index, name, now)
        p.mode = mode
        # The index already names every literal text check. Large sets of
        # those can keep their full order without constructing every branch.
        current = index.nodes.get(cur[4]) if cur is not None else None
        if (mode == "value" and len(index.reads.get(name) or ()) >= 256
                and not isinstance(current, renpy.ast.Menu)):
            cursor = _URMPTextCursor(index, name, cur)
            for step in cursor.read(18):
                if step:
                    p.text_cursor = cursor
                    p.win_verdict = (u"Checked in %d places" % cursor.count, "other")
                    yield p
                    return
                yield

        rows, writes = python_list(), python_list()
        for _step in _urmp_read_rows(index, name, rows):
            yield
        for _step in _urmp_read_writes(index, name, writes):
            yield

        # --- edge states -------------------------------------------------
        if not rows and not writes:
            for funcs in _urmp_read_function_mentions(name):
                if funcs is None:
                    yield
            if funcs:
                p.message = (u"The story script never uses %s directly. The game's own code mentions it in %s. "
                             u"What that code does with it isn't shown." % (name, ", ".join("%s()" % f for f in funcs[:3])))
            else:
                p.message = (u"The story script never checks or sets %s by name. "
                             u"It may still be used in the game's screens or its own code." % name)
            p.win_verdict = (u"Does nothing in the story", "other")
            yield p
            return

        # --- where it is checked ------------------------------------------
        for r in rows:
            yield
            r.summary = _urmp_summary(r.block, budget, 6)
            r.status = _urmp_status(r.label, r.file, r.line, r.summary.first_node, cur, seen)
            r.weight = _urmp_weight(r.summary, index, budget)
        rows = [r for r in rows if r.kind != "loop"]

        # An on/off value: which side of it each check plays.
        if mode == "bool":
            on_value, off_value = (1, 0) if _urmp_isint(now) else (True, False)
            for r in rows:
                yield
                _t, mine, _o = _urmp_atoms(r.cond, name)
                on = _urm_builtins.all(_urmp_ev(a, name, on_value) is True for a in mine) if mine else False
                off = _urm_builtins.all(_urmp_ev(a, name, off_value) is True for a in mine) if mine else False
                r.side = None if on == off else ("on" if on else "off")

        # --- who sets it --------------------------------------------------
        mass = python_set()
        if _urm_builtins.any(write.menu is not None for write in writes):
            for step in _urmp_read_mass_labels(index):
                if step is None:
                    yield
                else:
                    mass = step
        menus = python_dict()
        menu_order = python_list()
        auto = python_list()
        for w in writes:
            yield
            w.status = _urmp_status(w.label, w.file, w.line, None, cur, seen)
            if w.menu is not None:
                # An option that names the variable itself - "set
                # switch_213 to True" - is the game's own scene-select or
                # cheat menu, not a story choice.
                if w.scene in mass or name.lower() in (u"%s" % (w.option,)).lower():
                    continue
                g = menus.get(id(w.menu))
                if g is None:
                    g = python_list()
                    menus[id(w.menu)] = g
                    menu_order.append(w.menu)
                g.append(w)
            else:
                auto.append(w)

        current_menu = None
        if cur is not None:
            for m in menu_order:
                if id(m) == cur[4]:
                    current_menu = m
            for r in rows:
                if r.kind == "option" and id(r.node) == cur[4]:
                    current_menu = r.node

        # Set again before it matters: in most scenes that check it, the
        # game sets it itself shortly before.
        overwritten = False
        reading_scenes = python_dict()
        for r in rows:
            reading_scenes.setdefault(r.scene, r.line)
        if len(reading_scenes) >= 3:
            reset = python_set()
            for w in auto:
                yield
                if w.op == "=" and w.scene in reading_scenes and w.line < reading_scenes[w.scene]:
                    reset.add(w.scene)
            reset_here = len(reset)
            if reset_here * 10 >= len(reading_scenes) * 8:
                overwritten = True

        for _step in _urmp_window(p, name, now, mode, rows, menus, menu_order, auto,
                                  current_menu, seen, overwritten):
            yield
        yield p


    # ------------------------------------------------------------------
    # What the screen calls
    # ------------------------------------------------------------------

    def urmi_ui(key, default=None):
        return _urmp_bucket("ui").get(key, default)

    def urmi_ui_set(key, value):
        _urmp_bucket("ui")[key] = value
        renpy.restart_interaction()

    def urmi_ui_toggle(key):
        ui = _urmp_bucket("ui")
        ui[key] = not ui.get(key, False)
        renpy.restart_interaction()
