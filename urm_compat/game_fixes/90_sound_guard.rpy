# ---------------------------------------------------------------------------
# Game bug guard: a sound file the game cannot find
# ---------------------------------------------------------------------------
#
# A game that plays a file it does not ship ("maleorg2ogg" for maleorg2.ogg,
# The Visit 1.0) stops with "Couldn't find file" only while
# config.debug_sound is on. Older engines (7.3.5, 7.4.5 and 7.5 among the
# props) turn it on at init 1700 for any game whose config.developer is
# true - and The Visit's is the string "false", which is true. Released
# games, and newer engines (7.8.2 and 8.5.0 among the props: it starts as
# False there), play nothing instead.
#
# Setting it off here, before init 1700, gives every engine that answer: the
# missing sound is not heard and the story goes on. Each sound error the
# engine has (a missing or broken file, music or sound, played or queued)
# reads this one switch, so nothing else is touched.

init 999 python:

    def _urmsnd_quiet():
        """Sound errors off: a missing or broken sound file plays nothing."""
        config.debug_sound = False

    _urmsnd_quiet()
