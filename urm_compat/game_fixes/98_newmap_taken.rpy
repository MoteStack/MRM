# Story line's visit strip. The journal in 97 owns all saved data.
init 999 python:

    _URMNM_TAKEN_SCAN = "story taken visits"
    _URMNM_TAKEN_INSPECT = "story taken visit inspection"
    _URMNM_VISIT_STRIP_HEIGHT = 54

    _URMNMTakenRow = _urmnm_namedtuple("URMNMTakenRow", "serial words note")
    _URMNMTakenFork = _urmnm_namedtuple("URMNMTakenFork", "section captions next_captions jump")

    def urmnm_visit_strip_view():
        # The canvas lives in session memory. Pass its strip to the used
        # screen's unsaved cache without a variable in the saved root scope.
        view = _urmnm_canvas_active()
        return view.taken if view is not None else None

    def _urmnm_taken_menu(row):
        if row is None or row[0] != "Menu" or row[3] is None:
            return None
        menu = _urmnm_route_node(row[1])
        index = row[3]
        if (type(menu) is renpy.ast.Menu and 0 <= index < len(menu.items)
                and menu.items[index][2] and menu.items[index][2][0].name == row[2]):
            return menu
        return None

    def _urmnm_taken_captions(row):
        if len(row) <= 9:
            return python_dict()
        return python_dict((index, words) for index, words in row[9] if words)

    def _urmnm_taken_fork_steps(journal, serial, last):
        row = journal.get(serial)
        menu = _urmnm_taken_menu(row)
        if menu is None:
            yield _URMWorkDone()
            return
        captions = _urmnm_taken_captions(row)
        selected = row[3]
        captions.setdefault(selected, u"Choice taken")
        offered = tuple((i, state) for i, state in row[4] if i in captions)
        if not _urm_builtins.any(i == selected for i, state in offered):
            offered = tuple(sorted(offered + ((selected, "unknown"),)))
        following, next_captions, jump = None, None, None
        number = serial + 1
        while number <= last:
            found = journal.get(number)
            if found is None:
                break
            if found[0] == "Menu":
                if _urmnm_taken_menu(found) is not None and found[7] >= row[7]:
                    following = found
                    next_captions = _urmnm_taken_captions(found)
                break
            if (jump is None and found[0] == "Jump" and found[5] == row[6]
                    and _urmnm_route_node(found[2]) is not None):
                jump = found[2]
            number += 1
            yield None
        branches = ()
        if following is not None:
            options = tuple((i, state) for i, state in following[4] if i in next_captions)
            branches = (_URMNMStockArm(selected, None, following[1], following[5],
                                       following[7] - row[7], options),)
        section = _URMNMStockSection(menu, row[5], offered, branches, selected)
        yield _URMWorkDone(_URMNMTakenFork(section, captions, next_captions, jump))

    class _URMNMVisitStrip(InputValue):
        default = True
        editable = True

        def __init__(self, view):
            self.view = view
            self.journal = getattr(store, "_urmnm_route_journal", None) if not store._in_replay else None
            self.last = getattr(store, "_urmnm_route_serial", 0) if self.journal else 0
            self.finding = False
            self.query = u""
            self.rows = python_list()
            self.cursor = 1
            self.first = 0
            self.pitch = max(1, int(round(188 * view.scale)))
            self.page = max(8, config.screen_width // self.pitch + 2)
            self.want = self.page
            self.aim = None
            self.match = None
            self.no_match = False
            self.adj = ui.adjustment(changed=self.scrolled, step=self.pitch)

        def toggle_find(self):
            self.finding = not self.finding
            if not self.finding:
                self.set_text(u"")
            renpy.restart_interaction()

        def get_text(self):
            return self.query

        def set_text(self, words):
            if words == self.query:
                return
            _urm_work_cancel(_URMNM_TAKEN_SCAN)
            _urm_work_cancel(_URMNM_TAKEN_INSPECT)
            self.query = words
            self.match = None
            self.no_match = False
            self.aim = None
            self.read(0 if words.strip() else None)
            renpy.restart_interaction()

        def enter(self):
            if self.query.strip():
                _urm_work_cancel(_URMNM_TAKEN_SCAN)
                self.read(self.match + 1 if self.match is not None else 0)
                renpy.restart_interaction()
            raise renpy.IgnoreEvent()

        def scrolled(self, value):
            first = max(0, int(value / self.pitch))
            if first != self.first:
                self.first = first
                self.want = max(self.want, first + self.page)
                if not self.busy():
                    self.read()
                renpy.restart_interaction()

        def prepare(self, width):
            # The fixed-width cards and spacers give the viewport its full
            # length. Mount the visible rows for the new offset in this
            # interaction, before native rendering measures the viewport.
            target = self.adj.value if self.aim is None else self.aim
            offset = max(0, min(target, len(self.rows) * self.pitch - width))
            # The adjustment's getter still clamps against the old range.
            self.adj.value = offset
            self.first = int(offset / self.pitch)
            self.aim = None

        def append_next(self):
            serial = self.cursor
            self.cursor += 1
            row = self.journal.get(serial)
            if _urmnm_taken_menu(row) is not None:
                words = _urmnm_taken_captions(row).get(row[3], u"Choice taken")
                self.rows.append(_URMNMTakenRow(serial, words, u"Visit %d" % (len(self.rows) + 1)))

        def find(self, start):
            terms = self.query.lower().split()
            at = start
            stop = None
            while True:
                if stop is not None and at >= stop:
                    break
                if at < len(self.rows):
                    folded = self.rows[at].words.lower()
                    if _urm_builtins.all(term in folded for term in terms):
                        self.match = at
                        self.want = max(self.want, at + self.page)
                        self.aim = at * self.pitch
                        return
                    at += 1
                elif self.cursor <= self.last:
                    self.append_next()
                elif start and stop is None:
                    at, stop = 0, start
                else:
                    break
                yield None
            self.match = None
            self.no_match = True

        def batch(self, search_from):
            if search_from is not None:
                self.no_match = False
                for result in self.find(search_from):
                    yield result
            while self.cursor <= self.last and len(self.rows) < self.want:
                self.append_next()
                yield None

        def read(self, search_from=None):
            if search_from is None and (self.cursor > self.last or len(self.rows) >= self.want):
                return
            steps = self.batch(search_from)
            deadline = _urmnm_canvas_clock() + .0035
            for _step in steps:
                if _urmnm_canvas_clock() >= deadline:
                    break
            else:
                return

            def remainder():
                for _step in steps:
                    yield None
                yield _URMWorkDone()

            _urm_work_slices(_URMNM_TAKEN_SCAN, remainder, self.scan_done, True)

        def scan_done(self, _unused):
            if self.view.taken is self:
                renpy.restart_interaction()

        def busy(self):
            return _urm_builtins.any(_urm_work_state(job) in ("waiting", "running")
                                     for job in (_URMNM_TAKEN_SCAN, _URMNM_TAKEN_INSPECT))

        def visible(self):
            return self.rows[self.first:self.first + self.page]

        def marked(self):
            return self.rows[self.match].serial if self.match is not None else None

        def inspect(self, serial):
            view = self.view
            if view.taken is not self or _urmnm_canvas_active() is not view:
                return
            steps = _urmnm_taken_fork_steps(self.journal, serial, self.last)
            stamp = view.stamp

            def selected(fork):
                if (fork is not None and _urmnm_canvas_active() is view and view.stamp == stamp
                        and view.taken is self):
                    view.close_taken()
                    view.show_section(fork.section, visit=fork)
                renpy.restart_interaction()

            deadline = _urmnm_canvas_clock() + .0035
            for result in steps:
                if isinstance(result, _URMWorkDone):
                    selected(result.result)
                    return
                if _urmnm_canvas_clock() >= deadline:
                    break
            _urm_work_slices(_URMNM_TAKEN_INSPECT, lambda: steps, selected, True)

    class _URMNMVisitGround(renpy.Displayable):
        def __init__(self, width, height, scale, strip=None):
            super(_URMNMVisitGround, self).__init__()
            self.width, self.height, self.scale = width, height, scale
            self.strip = strip

        def render(self, width, height, st, at):
            result = renpy.Render(self.width, self.height)
            if self.strip is not None:
                result.canvas().rect(urmk_colour("story-card-rim"), (0, 0, self.width, 1))
                return result
            radius = URMK_STORY_RADII["back-outer"]
            _urmnm_canvas_rect(result, urmk_colour("story-card-rim"), radius, 0, 0,
                                self.width, self.height, self.scale)
            _urmnm_canvas_rect(result, urmk_colour("story-back-fill"), radius - 1, 1, 1,
                                self.width - 2, self.height - 2, self.scale)
            return result

        def event(self, ev, x, y, st):
            if self.strip is None or not (0 <= x < self.width and 0 <= y < self.height):
                return None
            events = _urmnm_canvas_events
            if ev.type in (events.MOUSEBUTTONDOWN, events.MOUSEBUTTONUP, getattr(events, "MOUSEWHEEL", -1)):
                if ev.type == events.MOUSEBUTTONUP and ev.button == 3:
                    self.strip.view.toggle_taken()
                raise renpy.IgnoreEvent()

    def _urmnm_taken_text(words, role, scale, width):
        word, size, _height, _baseline = _urmnm_canvas_font(words, role, scale)
        if size <= width:
            return word
        lo, hi = 0, len(words)
        while lo < hi:
            middle = (lo + hi + 1) // 2
            if _urmnm_canvas_font(words[:middle] + u"\u2026", role, scale)[1] <= width:
                lo = middle
            else:
                hi = middle - 1
        return _urmnm_canvas_font(words[:lo] + u"\u2026", role, scale)[0]
