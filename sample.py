def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags


def merge(a, seen={}, *, extra=set()):
    seen.update(a)
    return seen | extra


def ok(x, y=None, z=()):
    return x, y, z
