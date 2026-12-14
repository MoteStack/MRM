# Native route evidence for Story line. Loaded after Take and Alerts, so the
# chosen If arm is the engine's final continuation, including a native override.
init 999 python:

    import os as _urmnm_route_os
    import threading as _urmnm_route_threads


    class _URMNMRouteLive(python_object):
        def __init__(self):
            self.epoch = _urmnm_route_os.urandom(16)
            self.restoring = False
            self.loaded = False
            self.recovery = None
            self.pending = None
            self.seen_pick = None
            self.sequence = 0
            self.forecasts = python_dict()
            self.saved_input = None
            self.replayed = ()
            self.replayed_says = 0

    _URMNM_ROUTE_LIVE = _URMNMRouteLive()
    _URMNM_CAPTION_INK = _URMNMCaptionInk()
    _URMNM_CAPTION_INK.install()
    _URMNM_ROUTE_LIMIT = 48
    _URMNM_ROUTE_SAVE_THREAD = _urmnm_route_threads.current_thread()

    _URMNM_ROUTE_FORECAST_LIMIT = 12


    def _urmnm_route_owner():
        return _URMNM_ROUTE_LIVE.epoch, id(renpy.game.script), store._in_replay

    def _urmnm_route_visit_known(receipts, replay):
        return len(receipts) < _URMNM_ROUTE_LIMIT and (replay or not _URMNM_ROUTE_LIVE.loaded)

    def _urmnm_route_receipts(context):
        """Immutable visits in the current script and native play or Replay."""
        record = getattr(store, "_urmnm_route_record", ())
        if context.rollback and record and record[0] == _urmnm_route_owner():
            return record[1]
        return ()

    def _urmnm_route_loaded():
        # A pre-MRM save may have no value to restore over the live store
        # slot. Neither that slot nor its backed-up rollback values can
        # establish any history on the other side of a load.
        _URMNM_ROUTE_LIVE.epoch = _urmnm_route_os.urandom(16)
        _URMNM_ROUTE_LIVE.restoring = True
        _URMNM_ROUTE_LIVE.saved_input = getattr(renpy.game.log, "_urmnm_input_witness", None)
        _URMNM_ROUTE_LIVE.replayed = ()
        _URMNM_ROUTE_LIVE.replayed_says = 0
        _URMNM_ROUTE_LIVE.loaded = True
        _URMNM_ROUTE_LIVE.recovery = None
        _URMNM_ROUTE_LIVE.pending = None
        _URMNM_ROUTE_LIVE.forecasts.clear()
        store._urmnm_route_record = ()
        store._urmnm_route_resumed_at = ()
        if renpy.get_screen("urmnm_story", layer=_urmi_layer) is not None:
            urmnm_story_close()

    def _urmnm_route_started():
        if not store._in_replay:
            _URMNM_ROUTE_LIVE.epoch = _urmnm_route_os.urandom(16)
            _URMNM_ROUTE_LIVE.restoring = False
            _URMNM_ROUTE_LIVE.loaded = False
            _URMNM_ROUTE_LIVE.saved_input = None
            _URMNM_ROUTE_LIVE.replayed = ()
            _URMNM_ROUTE_LIVE.replayed_says = 0
            _URMNM_ROUTE_LIVE.recovery = None
            _URMNM_ROUTE_LIVE.pending = None
            _URMNM_ROUTE_LIVE.forecasts.clear()

    # The native log belongs to one save. Its primitive witness survives the
    # engine's load-time rewind, while ordinary rollback still owns the journal.
    # Only replayed transitions matching a witnessed suffix can be reinstated.
    _URMNM_LOAD_TAIL = 8

    def _urmnm_route_checkpoint(node, caller, interaction):
        serial = getattr(store, "_urmnm_route_serial", 0)
        journal = getattr(store, "_urmnm_route_journal", None)
        log = renpy.game.log
        if not serial or not journal:
            log._urmnm_input_witness = None
            return
        first = max(1, serial - _URMNM_LOAD_TAIL)
        tail = tuple(journal[i] for i in range(first, serial + 1))
        log._urmnm_input_witness = (node.name, caller, interaction,
                                    getattr(store, "_urmnm_route_advances", 0), serial, tail)

    def _urmnm_route_restore_input(node, caller, interaction):
        live = _URMNM_ROUTE_LIVE
        witness, live.saved_input = live.saved_input, None
        if not witness or witness[:3] != (node.name, caller, interaction):
            return
        name, frame, kind, advances, serial, tail = witness
        seen = getattr(store, "_urmnm_route_serial", 0)
        missing = serial - seen
        if missing < 0 or missing > _URMNM_LOAD_TAIL or missing > len(tail) - bool(seen):
            return
        journal = getattr(store, "_urmnm_route_journal", None)
        if seen and (not journal or journal.get(seen) != tail[-missing-1]):
            return
        rows = tail[-missing:] if missing else ()
        path = tuple(row[:3] + row[5:7] for row in rows)
        if missing and live.replayed[-missing:] != path:
            return
        delta = advances - getattr(store, "_urmnm_route_advances", 0)
        if delta != live.replayed_says:
            return
        if delta and (not isinstance(node, renpy.ast.Say) or type(node.what) not in _urmsg_texts
                      or "[" in node.what or "{" in node.what or "%" in node.what
                      or _urmnm_stock_says(node, python_dict()) != 1):
            # A replayed wait within the same source statement may be a
            # different native input. Preserve the checkpoint in that case.
            return
        if rows and journal is None:
            journal = renpy.python.RevertableDict()
            store._urmnm_route_journal = journal
        for number, row in enumerate(rows, seen + 1):
            journal[number] = row
            if row[0] == "Menu":
                store._urmnm_route_last_menu = number
        store._urmnm_route_serial = serial
        store._urmnm_route_advances = advances

    def _urmnm_route_interaction():
        # The engine clears after_rollback before drawing and handling
        # input. Capture it for this interaction, never the recovery prefix.
        if len(renpy.game.contexts) != 1 or store._in_replay:
            return
        context = renpy.game.context()
        interaction = getattr(context.info, "_current_interact_type", None)
        if interaction not in ("menu", "say") or not context.rollback:
            return
        current = _urmnm_route_node(context.current)
        if (current is None or _urmsg_engine_file(current.filename)
                or (type(current).__name__ != "Menu" and not _urmnm_route_say(current))):
            return
        caller = _urmnm_route_caller(context)
        if _URMNM_ROUTE_LIVE.restoring:
            _urmnm_route_restore_input(current, caller, interaction)
        _urmnm_route_checkpoint(current, caller, interaction)
        if renpy.game.after_rollback:
            note = u"Restored save" if _URMNM_ROUTE_LIVE.restoring else u"After rollback"
            _URMNM_ROUTE_LIVE.recovery = (note, _urmnm_route_position(context.current,
                                                                   _urmnm_route_caller(context)))
        if _URMNM_ROUTE_LIVE.restoring:
            _URMNM_ROUTE_LIVE.restoring = False

    def _urmnm_route_context_note(current, caller):
        if store._in_replay:
            return None
        recovery = _URMNM_ROUTE_LIVE.recovery
        if recovery is not None and _urmnm_route_at_position(recovery[1], current.name, caller):
            return recovery[0]
        if _urmnm_route_resume_here(current, caller):
            return u"After Replay"
        return None

    def _urmnm_route_position(name, caller):
        return (_urmnm_route_owner(), name, caller, getattr(store, "_urmnm_route_record", ()))

    def _urmnm_route_at_position(position, name, caller):
        current = _urmnm_route_position(name, caller)
        return bool(position) and position[:3] == current[:3] and position[3] is current[3]

    def _urmnm_route_after_replay(previous):
        def resumed():
            context = renpy.game.context()
            _URMNM_ROUTE_LIVE.recovery = None
            store._urmnm_route_resumed_at = _urmnm_route_position(context.current,
                                                                _urmnm_route_caller(context))
            if previous is not None:
                return previous()
        return resumed

    def _urmnm_route_resume_here(current, caller):
        observed = getattr(store, "_urmnm_route_resumed_at", ())
        return _urmnm_route_at_position(observed, current.name, caller)

    def _urmnm_route_caller(context):
        return tuple(context.call_location_stack), tuple(context.return_stack)


    def _urmnm_route_choice(previous):
        def choose(action, *args, **kwargs):
            context = renpy.game.context()
            live = _URMNM_ROUTE_LIVE
            try:
                if (live.pending is not None and context is live.pending[0]
                        and not store._in_replay and not renpy.in_fixed_rollback()):
                    menu = live.pending[1]
                    live.seen_pick = _urmn_seen_pending(menu, action)
                    options = _urmnm_route_stock_options(menu, action)
                    if options:
                        # Commit the native offering even if preview cannot read an arm.
                        live.pending = (context, menu, action.value, options, ())
                        forecast = _urmnm_stock_forecast(menu, _urmnm_route_caller(context), options, action.value)
                        live.pending = (context, menu, action.value, options, forecast)
            except Exception:
                # Native choice delivery is independent of the map.
                pass
            return previous(action, *args, **kwargs)
        return choose

    def _urmnm_route_record_transition(receipt, pending=None):
        kind, source, target, before, after = receipt
        selected, offered, key = None, (), None
        live = _URMNM_ROUTE_LIVE
        if kind == "Menu":
            menu = _urmnm_route_node(source)
            if pending is not None and len(pending) == 5:
                _context, _menu, index, offered, forecast = pending
                entry = menu.items[index][2][0]
                if entry.name == target:
                    selected = index
                    live.sequence += 1
                    key = (live.epoch, live.sequence)
                    live.forecasts[key] = forecast
                    live.forecasts.pop((live.epoch, live.sequence - _URMNM_ROUTE_FORECAST_LIMIT), None)
            if selected is None:
                offered = ()
                if menu.next is not None and target == menu.next.name:
                    return  # The engine can skip a menu without choosing an arm.
                # The actual exit can identify an arm even when its presenter
                # is opaque. It establishes no facts about its siblings.
                matches = [i for i, (_words, _guard, block) in enumerate(menu.items)
                           if block and block[0].name == target]
                if len(matches) == 1:
                    selected = matches[0]
        elif kind != "Jump":
            # Call/return frames already travel with both ends of each
            # witnessed choice and jump in the retained decision history.
            return
        number = getattr(store, "_urmnm_route_serial", 0) + 1
        journal = getattr(store, "_urmnm_route_journal", None)
        if journal is None:
            # Rebind on first play. Mutating a clean-store default in place
            # can leave its root out of a Ren'Py 8 save.
            journal = renpy.python.RevertableDict()
            store._urmnm_route_journal = journal
        advances = getattr(store, "_urmnm_route_advances", 0)
        row = receipt[:3] + (selected, offered, before, after, advances, key)
        if kind == "Menu" and offered:
            # These captions passed the native paint and focus witness. Keep
            # the observed words so a later language or script change cannot
            # silently relabel a saved visit.
            row += (tuple((i, menu.items[i][0]) for i, state in offered
                          if state in ("offered", "disabled")),)
        journal[number] = row
        store._urmnm_route_serial = number

        if kind == "Menu":
            store._urmnm_route_last_menu = number

    def _urmnm_route_save_json(metadata):
        # The engine calls this after freezing the save. Autosave can run
        # on another thread while play advances, so its live route is not
        # evidence about the snapshot that was serialized.
        if (_urmnm_route_threads.current_thread() is not _URMNM_ROUTE_SAVE_THREAD
                or store._in_replay or _URMNM_ROUTE_LIVE.restoring):
            return
        journal = getattr(store, "_urmnm_route_journal", None)
        if not journal:
            return
        words = python_list()
        # The serial belongs to this rollback store. Historical receipts
        # already contain the observed caption, across journal formats.
        number = 1
        last = getattr(store, "_urmnm_route_serial", 0)
        while number <= last:
            row = journal.get(number)
            if row and row[0] == "Menu" and len(row) > 9:
                for selected, caption in row[9]:
                    if selected == row[3]:
                        words.append(caption)
                        break
            number += 1
        if words:
            metadata["mrm_choices_v1"] = (words, False)

    def _urmnm_route_previous(current, caller):
        """The last selected stock fork, even when the map was never opened."""
        if (store._in_replay or type(current) is not renpy.ast.Menu
                or caller != _urmnm_route_caller(renpy.game.context())
                or current.name != renpy.game.context().current):
            return None
        journal = getattr(store, "_urmnm_route_journal", None)
        row = journal.get(getattr(store, "_urmnm_route_last_menu", 0)) if journal is not None else None
        advances = getattr(store, "_urmnm_route_advances", 0)
        if not row or row[3] is None or not row[4] or advances < row[7]:
            return None
        source = _urmnm_route_node(row[1])
        if (type(source) is not renpy.ast.Menu or not 0 <= row[3] < len(source.items)
                or not source.items[row[3]][2] or source.items[row[3]][2][0].name != row[2]):
            return None
        return (row, advances - row[7],
                _URMNM_ROUTE_LIVE.forecasts.get(row[8]))

    def _urmnm_route_advance(previous):
        def interact(*args, **kwargs):
            if (kwargs.get("type") == "say" and not store._in_replay
                    and len(renpy.game.contexts) == 1):
                context = renpy.game.context()
                node = _urmnm_route_node(context.current)
                if context.rollback and node is not None and not _urmsg_engine_file(node.filename):
                    if _URMNM_ROUTE_LIVE.restoring:
                        _URMNM_ROUTE_LIVE.replayed_says += 1
                    else:
                        store._urmnm_route_advances = getattr(store, "_urmnm_route_advances", 0) + 1
            return previous(*args, **kwargs)
        return interact

    def _urmnm_route_observe(previous, kind):
        def execute(node, *args, **kwargs):
            context = renpy.game.context()
            if (context.current != node.name or not context.rollback
                    or (not store._in_replay and len(renpy.game.contexts) != 1)
                    or _urmsg_engine_file(node.filename)):
                return previous(node, *args, **kwargs)

            caller = _urmnm_route_caller(context)
            pending = seen_pick = None
            if kind == "Menu" and not store._in_replay:
                _URMNM_CAPTION_INK.begin()
                _URMNM_ROUTE_LIVE.pending = (context, node)
                _URMNM_ROUTE_LIVE.seen_pick = None
                try:
                    result = previous(node, *args, **kwargs)
                    pending = _URMNM_ROUTE_LIVE.pending
                    seen_pick = _URMNM_ROUTE_LIVE.seen_pick
                finally:
                    _URMNM_ROUTE_LIVE.pending = None
                    _URMNM_ROUTE_LIVE.seen_pick = None
            else:
                result = previous(node, *args, **kwargs)
            if _URMNM_ROUTE_LIVE.restoring and not store._in_replay:
                # The engine can replay a prefix before it reaches the
                # restored interaction. It still identifies that as rollback.
                if renpy.game.after_rollback:
                    target = context.next_node
                    if (kind in ("Menu", "Jump") and target is not None and renpy.game.context() is context):
                        step = (kind, node.name, target.name, caller, _urmnm_route_caller(context))
                        _URMNM_ROUTE_LIVE.replayed = (_URMNM_ROUTE_LIVE.replayed + (step,))[-_URMNM_LOAD_TAIL:]
                    return result
                _URMNM_ROUTE_LIVE.restoring = False
            target = context.next_node
            if target is not None and renpy.game.context() is context:
                receipt = (kind, node.name, target.name, caller, _urmnm_route_caller(context))
                visits = _urmnm_route_receipts(context)
                store._urmnm_route_record = (_urmnm_route_owner(),
                                            (visits + (receipt,))[-_URMNM_ROUTE_LIMIT:])
                if not store._in_replay:
                    if kind == "Menu":
                        _urmn_seen_record(node, seen_pick, target)
                    _urmnm_route_record_transition(receipt, pending)
            return result

        # These marks also identify the native wrappers used by Take and Alerts.
        execute._urmf = getattr(previous, "_urmf", False)
        execute._urmal = getattr(previous, "_urmal", False)
        return execute

    for _urmnm_ast_kind in ("Label", "Menu", "If", "Jump", "Call", "Return"):
        _urmnm_ast_type = getattr(renpy.ast, _urmnm_ast_kind)
        _urmnm_ast_type.execute = _urmnm_route_observe(_urmnm_ast_type.execute, _urmnm_ast_kind)
    renpy.ui.ChoiceReturn.__call__ = _urmnm_route_choice(renpy.ui.ChoiceReturn.__call__)
    # Count actual native dialogue interactions, including untimed waits
    # within a line. A noninteractive say never opens this interaction.
    renpy.ui.interact = _urmnm_route_advance(renpy.ui.interact)
    config.after_load_callbacks.append(_urmnm_route_loaded)
    config.start_callbacks.append(_urmnm_route_started)
    config.interact_callbacks.append(_urmnm_route_interaction)
    config.save_json_callbacks.append(_urmnm_route_save_json)
    config.after_replay_callback = _urmnm_route_after_replay(config.after_replay_callback)
    _urmn_seen_install()
