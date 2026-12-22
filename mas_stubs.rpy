# Temporary stub for VS Code diagnostics - keep outside MAS-TrueColors/
init -1000 python in mas_submod_utils:
    class Submod:
        def __init__(self, *args, **kwargs):
            pass

    def isSubmodInstalled(*args, **kwargs):
        return False

init -1000 python in mas_affection:
    AFF_MAX = 1000000
    _AFF_MAX = 1000000

    def _setAffection(val, *args, **kwargs):
        pass

init -1000 python:
    EV_ACT_PUSH = "push"

    class _DummyPersistent:
        event_database = {}

    persistent = _DummyPersistent()
    m = Character("Monika")

    def mas_getAffection():
        return 0

    def addEvent(*args, **kwargs):
        pass

    def Event(*args, **kwargs):
        return None


# TODO: Deletion required when mod published