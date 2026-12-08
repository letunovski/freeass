"""Public task specifications, starting code, independent test cases."""

CASES = {
    "unique": (
        "Fix app.py: unique(values) must accept iterable strings or integers and return a list of first appearances, preserving order without modifying the input.",
        "def unique(values):\n    return sorted(set(values))\n",
        [((["b","a","b","a","c"],), ["b","a","c"]), (([3,1,3,2],), [3,1,2]), (([],), []), ((["x","x","y"],), ["x","y"])],
        "def unique(values):\n    return list(dict.fromkeys(values))\n",
    ),
    "chunks": (
        "Fix app.py: chunks(values, size) returns a list of consecutive slices from the input list, keeping the final partial slice. A size below 1 must raise ValueError.",
        "def chunks(values, size):\n    return [values[i:i+size] for i in range(0, len(values)-size+1, size)]\n",
        [(([1,2,3],2), [[1,2],[3]]), (([1],5), [[1]]), (([],4), []), (([0,1],1), [[0],[1]]), (([1],0), ValueError), (([],-1), ValueError)],
        "def chunks(values, size):\n    if size < 1:\n        raise ValueError('size')\n    return [values[i:i+size] for i in range(0,len(values),size)]\n",
    ),
    "join": (
        "Fix app.py: join_names(values) takes a list of strings or None. Return the nonblank strings stripped of leading/trailing whitespace, joined by comma and space, preserving order and case.",
        "def join_names(values):\n    return ','.join(v for v in values if v)\n",
        [(([" alice ",None," ","Bob"],), "alice, Bob"), (([],), ""), (([None,"  "],), ""), ((["A","a","\tB\n"],), "A, a, B")],
        "def join_names(values):\n    return ', '.join(v.strip() for v in values if v is not None and v.strip())\n",
    ),
    "merge": (
        "Fix app.py: merge(ranges) accepts unsorted pairs of integers (start <= end) and returns sorted tuples with overlapping closed intervals merged, including intervals sharing an endpoint. End-to-start distance 1 does not overlap. Preserve the input.",
        "def merge(ranges):\n    out = []\n    for a,b in ranges:\n        if out and a < out[-1][1]:\n            out[-1] = (out[-1][0], b)\n        else:\n            out.append((a,b))\n    return out\n",
        [(([(5,8),(3,5),(1,2)],),[(1,2),(3,8)]), (([(1,10),(2,3),(5,9)],),[(1,10)]), (([(1,1),(2,2)],),[(1,1),(2,2)]), (([],),[]), (([(4,4),(1,4)],),[(1,4)])],
        "def merge(ranges):\n    out=[]\n    for a,b in sorted(ranges):\n        if out and a <= out[-1][1]:\n            out[-1] = (out[-1][0], max(out[-1][1], b))\n        else:\n            out.append((a,b))\n    return out\n",
    ),
}
