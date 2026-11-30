# Native route evidence for Story line. Loaded after Take and Alerts, so the
# chosen If arm is the engine's final continuation, including a native override.
init 999 python:

    import os as _urmnm_route_os

    class _URMNMRouteLive(python_object):
        def __init__(self):
            self.epoch = _urmnm_route_os.urandom(16)
            self.restoring = False
            self.loaded = False
            self.recovery = None

    _URMNM_ROUTE_LIVE = _URMNMRouteLive()
    _URMNM_ROUTE_LIMIT = 48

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
        _URMNM_ROUTE_LIVE.loaded = True
        _URMNM_ROUTE_LIVE.recovery = None
        store._urmnm_route_record = ()
        store._urmnm_route_resumed_at = ()
        if renpy.get_screen("urmnm_story", layer=_urmi_layer) is not None:
            urmnm_story_close()

    def _urmnm_route_started():
        if not store._in_replay:
            _URMNM_ROUTE_LIVE.epoch = _urmnm_route_os.urandom(16)
            _URMNM_ROUTE_LIVE.restoring = False
            _URMNM_ROUTE_LIVE.loaded = False
            _URMNM_ROUTE_LIVE.recovery = None

    def _urmnm_route_interaction():
        # The engine clears after_rollback before drawing and handling
        # input. Capture it for this interaction, never the recovery prefix.
        if not renpy.game.after_rollback and not _URMNM_ROUTE_LIVE.restoring:
            return
        if len(renpy.game.contexts) != 1 or store._in_replay:
            return
        if renpy.game.after_rollback:
            context = renpy.game.context()
            current = _urmnm_route_node(context.current)
            if (current is None or not context.rollback or _urmsg_engine_file(current.filename)
                    or (type(current).__name__ != "Menu" and not _urmnm_route_say(current))):
                return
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

    def _urmnm_route_observe(previous, kind):
        def execute(node, *args, **kwargs):
            context = renpy.game.context()
            if (context.current != node.name or not context.rollback
                    or (not store._in_replay and len(renpy.game.contexts) != 1)
                    or _urmsg_engine_file(node.filename)):
                return previous(node, *args, **kwargs)

            caller = _urmnm_route_caller(context)
            result = previous(node, *args, **kwargs)
            if _URMNM_ROUTE_LIVE.restoring and not store._in_replay:
                # The engine can replay a prefix before it reaches the
                # restored interaction. It still identifies that as rollback.
                if renpy.game.after_rollback:
                    return result
                _URMNM_ROUTE_LIVE.restoring = False
            target = context.next_node
            if target is not None and renpy.game.context() is context:
                receipt = (kind, node.name, target.name, caller, _urmnm_route_caller(context))
                visits = _urmnm_route_receipts(context)
                store._urmnm_route_record = (_urmnm_route_owner(),
                                            (visits + (receipt,))[-_URMNM_ROUTE_LIMIT:])
            return result

        # These marks also identify the native wrappers used by Take and Alerts.
        execute._urmf = getattr(previous, "_urmf", False)
        execute._urmal = getattr(previous, "_urmal", False)
        return execute

    for _urmnm_ast_kind in ("Label", "Menu", "If", "Jump", "Call", "Return"):
        _urmnm_ast_type = getattr(renpy.ast, _urmnm_ast_kind)
        _urmnm_ast_type.execute = _urmnm_route_observe(_urmnm_ast_type.execute, _urmnm_ast_kind)
    config.after_load_callbacks.append(_urmnm_route_loaded)
    config.start_callbacks.append(_urmnm_route_started)
    config.interact_callbacks.append(_urmnm_route_interaction)
    config.after_replay_callback = _urmnm_route_after_replay(config.after_replay_callback)
