# Standalone overlay and the names found in older save files.

init 998 python:

    # Game store names can shadow Python's builtin functions (including all/any).
    try:
        import builtins as _urm_builtins
    except ImportError:
        import __builtin__ as _urm_builtins

    # A save can refer to classes held by old screens, even after removing
    # the mod that defined them. Keep that pickle data under its old name.
    # The module is registered for unpickling only, outside the game store.
    _URM_SAVE_NAMES = (
        ("store.x52URM", "progressDragged"), ("store.x52URM", "Var"),
        ("store.x52URM", "Input"), ("store.x52URM", "SetVarValue"),
        ("store.x52URM", "SettingsClass"), ("store.x52URM", "ProgressBarClass"),
        ("store.x52URM", "Tooltip"), ("store.x52URM", "Notification"),
        ("store.x52URM", "InputGroup"), ("store.x52URM", "URMFileStore"),
        ("store", "_URMRMiddleClick"), ("store", "urm_branch_close"),
        ("store", "urm_branch_dragged"),
        # The retired Route map (2026-12-06): a save made while it was
        # open holds its view and boxes in the screen's scope.
        ("store", "_URMMView"), ("store", "_URMMBox"))

    class _URMSaveName(python_dict):
        """What a save held under a name that is gone: kept, never used."""

        def __init__(self, *args, **kwargs):
            python_dict.__init__(self, *args, **kwargs)

        def __call__(self, *args, **kwargs):
            return None

    def _urm_save_names():
        import sys
        # the interpreter's own str: the store's is unicode on Ren'Py 7
        native = bytes if sys.version_info[0] == 2 else str
        modules = python_dict()
        for module, name in _URM_SAVE_NAMES:
            module, name = native(module), native(name)
            if module == "store":
                home = renpy.store
            elif module in modules:
                home = modules[module]
            elif module in sys.modules:
                continue
            else:
                found = renpy.python.StoreDict()
                found["__name__"] = module
                home = modules[module] = sys.modules[module] = renpy.python.StoreModule(found)
            setattr(home, name, type(name, (_URMSaveName,), {"__module__": module}))
        # An old _URMRMiddleClick holds the engine's own style object, which
        # pickles only inside a real displayable: saved again, it is the
        # plain Null that URM+ saves in its place since 2026-11-17
        # (81_rollback).
        renpy.store._URMRMiddleClick.__reduce__ = _urm_saved_as_null

    def _urm_saved_as_null(self):
        return (renpy.display.layout.Null, ())

    # A save keeps the screens shown on our layer, with whether each was
    # modal, and a load or a rollback brings them back. One whose screen is
    # gone draws nothing but stays modal and takes every click, so it is
    # taken off our layer before the interaction starts. A context made
    # before our layer was added (lint, the freeze probe) has no such layer.
    _URM_RETIRED_SCREENS = ("urm_route_map",)

    def _urm_drop_retired_screens():
        if _urm_own_layer not in renpy.game.context().scene_lists.layers:
            return
        for name in _URM_RETIRED_SCREENS:
            if renpy.get_screen(name, layer=_urm_own_layer) is not None:
                renpy.hide_screen(name, layer=_urm_own_layer)

    _urm_own_layer = "urmplus"
    # Owned overlay callbacks and underlays that cannot present a game choice.
    _urm_nonchoice_surfaces = python_list()

    def _urm_is_nonchoice_surface(candidate):
        return _urm_builtins.any(owned is candidate for owned in _urm_nonchoice_surfaces)

    if _urm_own_layer not in renpy.config.layers:
        renpy.config.layers.append(_urm_own_layer)
    _urm_save_names()
    renpy.config.interact_callbacks.append(_urm_drop_retired_screens)
