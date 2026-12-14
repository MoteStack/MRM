    # ------------------------------------------------------------------
    # Maze rows and the walk behind the choice and check cards
    # ------------------------------------------------------------------
    #
    # What each way of a menu does, walked through its jumps and calls
    # (30_maze_walk), as rows and as the cached walk the cards in
    # 34_words read; and the next menu's counts worked out ahead while
    # its lines are read.

    def _urmm_outline(menu, blocks):
        """
        A plain-text form of the whole analysis, for tests and for the cards:
        one (common_texts, [(path, texts, end)]) per choice.
        """

        out = python_list()
        for arm in (_urmm_arms(menu, blocks) or ()):
            common, outcomes = _urmm_route(arm)
            out.append((
                [t for _g, t in common],
                [(" > ".join(labels), [t for _g, t in recs], end)
                 for labels, recs, end in outcomes]))
        return out

    def urm_maze_rows(segment):
        """
        Rows for one choice card. Records before the first fork are drawn as
        before; each different outcome after it is one row, its path in
        italics and its changes in code colours. Paths with identical
        outcomes share a row.
        """

        common, outcomes = _urmm_route(segment)

        if len(outcomes) == 1 and not outcomes[0][0]:
            rows = _urm_effects_records(common)
            note = outcomes[0][2]
            if note:
                if len(rows) == 1 and rows[0][1] == _urm_words("no tracked changes"):
                    rows = python_list()
                rows.append((_URM_ICON_GUARD, _urm_words(note)))
            return rows

        rows = python_list(_urm_effects_records(common, allow_empty=True))

        groups = python_list()
        index = python_dict()
        for labels, recs, note in outcomes:
            texts = tuple((g, t, n) for g, t, n in _urm_reduce(recs)[0])
            key = (texts, note)
            if key in index:
                groups[index[key]][0].append(labels)
            else:
                index[key] = len(groups)
                groups.append(([labels], texts, note))

        room = _URM_MAX_ROWS - len(rows)
        if len(groups) > room:
            room -= 1

        for n, (paths, texts, note) in enumerate(groups):
            if n >= room:
                rows.append((_URM_ICON_GUARD, _urm_words(
                    "+%d more outcomes" % (len(groups) - n))))
                break

            head = _urm_words(" / ".join(
                u" › ".join(_urm_clip(x, _URMM_LABEL_CHARS) for x in p)
                if p else "straight on"
                for p in paths) + ":") + " "
            if texts:
                body = ", ".join(_urmm_piece(g, t, c) for g, t, c in texts)
            else:
                body = _urm_words("no tracked changes")
            if note:
                body += " " + _urm_words("(%s)" % note)
            rows.append((_URM_ICON_GUARD, head + body))

        return rows

    def _urmm_piece(guards, text, count):
        """One change inside an outcome row, keeping its guards and count."""

        out = _urm_colorize(text)
        if count > 1:
            out += _urm_words("  x%d" % count)
        for guard in guards:
            if guard == "otherwise":
                out += " " + _urm_words("(otherwise)")
            else:
                out += " " + _urm_words("(only if ") + _urm_colorize(
                    guard[len("only if "):]) + _urm_words(")")
        return out

    def _urm_effects_records(records, allow_empty=False):
        """_urm_effects for records already walked rather than a block."""

        out = _urm_effects_from(records)
        if allow_empty and len(out) == 1 and out[0][1] == _urm_words("no tracked changes"):
            return python_list()
        return out

    def urm_maze_for(choices, menu=None):
        """The walked arms for a menu in the current call stack, cached by menu."""
        return _urmsg_drain(_urmm_maze_steps(choices, menu))

    def _urmm_maze_steps(choices, menu=None):
        """Walk the menu's effects a step at a time."""

        blocks = [_urm_choice_nodes(c) for c in choices]
        if not blocks or _urm_builtins.any(b is None for b in blocks):
            yield _URMSGDone(None)
            return

        # What was walked under another script is not this script's.
        gen = _urmsg_gen()
        if _urmm_st.gen != gen:
            _urmm_st.cache.clear()
            _urmm_st.gen = gen

        # The menu on screen is where the game is: its ways are walked with
        # the calls the game is inside (idea 7), and the answer is kept for
        # that menu reached through those calls.
        if menu is None:
            menu = _urm_menu_here()
        frames = _urmsg_frames(_urmsg_live_stack()) if menu is not None else python_list()
        sites = _urmsg_sites(frames)

        key = tuple(id(b) for b in blocks) + tuple(id(s) for s in sites)
        hit = _urmm_st.cache.get(key)

        if hit is None:
            plan = None
            for _said in _urmsg_plan_steps(menu, blocks, _URMM_REACH, sites):
                if isinstance(_said, _URMSGDone):
                    plan = _said.result
                    break
                yield _said
            if plan is None:
                yield _URMSGDone(None)
                return
            met = python_list()
            arms = None
            for _said in _urmm_arms_steps(menu, blocks, plan, frames, met):
                if isinstance(_said, _URMSGDone):
                    arms = _said.result
                    break
                yield _said
            if arms is None:
                yield _URMSGDone(None)
                return
            # the walk may have paused: what another reader kept meanwhile
            # under this key is as good, and is kept
            if _urmm_st.cache.get(key) is not None:
                hit = _urmm_st.cache[key]
        if hit is None:
            if len(_urmm_st.cache) > 64:
                _urmm_st.cache.clear()
            hit = python_list([arms, plan[1], None])
            _urmm_st.cache[key] = hit
            # Where the calls still go back to once the ways have met: the
            # search for later tests follows a `return` there.
            _urmm_st.cache[("after",) + key] = _urmsg_sites(
                met[0] if met and met[0] is not None else frames)

        # The later tests need the script index; computed once it is ready.
        # Only a complete answer is remembered: while the index is not ready,
        # or when reading it failed, the entry stays [arms, rejoin, None] and
        # the next call tries again.
        if hit[2] is None:
            try:
                index = _urmi_index()
            except Exception:
                index = None
            if index is not None and index.state == "ready":
                try:
                    dist, cut, ahead = _urmm_reach_later(
                        hit[1], _urmm_st.cache.get(("after",) + key) or ())
                    names = python_list()
                    for arm in hit[0]:
                        _urmm_names(arm, names)
                    found = _urmm_later(hit[1], names, index, dist)
                    rows = python_list(
                        _urmm_later_rows(_urmm_later(
                            hit[1], _urmm_names(arm), index, dist))
                        for arm in hit[0])
                    hit[2] = rows
                    hit.append(found)
                    # What can run later, for urm_choice_costs - none when
                    # the search was cut short: a check further on would
                    # read as never made.
                    hit.append(None if cut else dist)
                    hit.append(None if cut else _urmm_code_reads(ahead))
                except BaseException:
                    pass

        yield _URMSGDone(hit)

    # ---- ahead of the player: count the coming menu's routes while its
    # lines are read. Live mutations and presentation are read at the menu.

    _URMM_AHEAD = 40         # statements looked through for the next menu

    def _urmm_next_menu_ahead(node):
        """The Menu statement a straight run of lines from node leads to,
        or None: stops at a jump, a call, a return, a check or a menu's
        end, where the way on is not the next line or the calls change."""

        steps = 0
        while node is not None and steps < _URMM_AHEAD:
            kind = _urmsg_kind(node)
            if kind == _URMSG_K_MENU:
                return node
            if kind >= _URMSG_K_RET or kind == _URMSG_K_USER:
                return None     # a return, jump, call, check, loop, python or a game's own
                                # statement (either may jump): not a straight run
            node = getattr(node, "next", None)
            steps += 1
        return None

    def _urmm_ahead_steps(menu):
        """Warm the counts the corner actually uses, one arm per step."""
        for counted in _urmn_choice_counts_steps(menu):
            if isinstance(counted, _URMSGDone):
                break
            yield counted
        yield _URMWorkDone()

    def _urmm_ahead_interact():
        """config.interact_callbacks: hand the worker the next menu's walk."""

        try:
            if not _urm_in_game() or not _urm_setting("showChoicesNotification"):
                return
            here = _urmsg_here()
            if here is None or _urmsg_kind(here) == _URMSG_K_MENU:
                return
            menu = _urmm_next_menu_ahead(getattr(here, "next", None))
            if menu is None or getattr(_urmm_st, "ahead", None) is menu:
                return
            _urmm_st.ahead = menu
            _urm_work_slices("corner card ahead", lambda: _urmm_ahead_steps(menu))
        except Exception:
            pass

    try:
        if _urmm_ahead_interact not in config.interact_callbacks:
            config.interact_callbacks.append(_urmm_ahead_interact)
    except Exception as error:
        print("MRM: the corner card is not worked out ahead (%s)" % (error,))

