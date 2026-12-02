"""Shot constructors shared by the part files."""


def S(end, set_, kind, cam, act, ov="", sfx=""):
    return dict(end=end, set=set_, kind=kind, cam=cam, act=act, ov=ov, sfx=sfx)


def NV(dur, set_, kind, cam, act, ov="", sfx=""):
    return dict(end=None, dur=dur, set=set_, kind=kind, cam=cam, act=act, ov=ov, sfx=sfx)


