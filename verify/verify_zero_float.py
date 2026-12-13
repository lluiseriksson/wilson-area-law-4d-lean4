#!/usr/bin/env python3
"""Independent finite checks for the Wilson manuscript. No Lean or numerical inputs."""
import ast
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import factorial, prod
from pathlib import Path

AXES = range(4)
O = (0, 0, 0, 0)
PLANES = tuple(combinations(AXES, 2))
ORIGIN = (-3, 1, 0, -2)


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def audit(source):
    nodes = tuple(ast.walk(ast.parse(source)))
    return (sum(isinstance(n, ast.Constant) and type(n.value).__name__ in
                {"float", "complex"} for n in nodes),
            sum(isinstance(n, ast.Div) for n in nodes),
            sum(isinstance(n, ast.Call) and
                (getattr(n.func, "id", "") in {"float", "complex"} or
                 getattr(n.func, "attr", "") in {"float", "complex", "from_float"})
                for n in nodes))


def log_bounds(x, terms):
    """Enclose log x by the atanh series and a positive geometric tail."""
    require(type(x) in (Q, int) and x > 1 and type(terms) is int and terms > 0, "log domain")
    t = Q(x - 1, x + 1)
    lo = 2 * sum(Q(t ** (2*j+1), 2*j+1) for j in range(terms))
    return lo, lo + Q(2*t ** (2*terms+1), (2*terms+1)*(1-t*t))


def constants():
    num = Q(393, 392)
    b0, b1 = (Q(v, 4) for v in log_bounds(num, 6))
    r0, r1 = log_bounds(2, 15)
    require(0 < b0 < b1 < Q(1, 1568), "endpoint enclosure")
    require(Q(56, 81) < r0 < r1 < 1, "log two")
    q0, q1 = Q(6*b0, r1), Q(6*b1, r0)
    require(0 < Q(55, 10000) < q0 < q1 < Q(1, 180), "area factor")
    require(196*(num-1) == Q(1, 2), "temporal endpoint")
    rho = 25*(num**6-1)
    require(0 < rho < Q(2, 5), "spacetime activity")
    require(1 + 1 + Q(1, 2) + Q(1, 6) + Q(5, 96) < Q(11, 4), "exp series")
    require(Q(11, 4)**5 < 180, "string tension")
    for h in range(9):
        for n in range(8):
            # Use rational test pairs satisfying r q = 6 beta.
            require(6*b1*r0**h*q1**n == r0**(h+1)*q1**(n+1), "moment step")
    partial = sum(Q(r1**j, factorial(j)) for j in range(1, 17))
    require(partial < 1, "partial series at upper log enclosure")
    return rho, q1


def step(x, i, s=1):
    return tuple(y + (s if j == i else 0) for j, y in enumerate(x))


def rectangle(x, i, j, a, b):
    """Generate a walk by stepping, recording positive representatives."""
    require(i in AXES and j in AXES and i != j, "axes")
    require(all(type(n) is int and n >= 0 for n in (a, b)), "sides")
    path = []
    for axis, sign, length in [(i, 1, a), (j, 1, b), (i, -1, a), (j, -1, b)]:
        for _ in range(length):
            y = step(x, axis, sign)
            path.append((x if sign > 0 else y, axis, sign))
            x = y
    return tuple(path)


def walk(x, word):
    for y, i, s in word:
        require(s in (1, -1) and x == (y if s == 1 else step(y, i)), "broken path")
        x = step(x, i, s)
    return x


def reduce_word(word):
    out = []
    for x, i, s in word:
        if out and out[-1] == (x, i, -s):
            out.pop()
        else:
            out.append((x, i, s))
    return tuple(out)


def flux(word, i, j, cell):
    u, v = cell
    return sum(s for x, d, s in word if d == i and x[i] == u and x[j] <= v)


def check_rectangle(i, j, a, b, x=ORIGIN):
    w = rectangle(x, i, j, a, b)
    require(walk(x, w) == x and len(w) == 2*(a+b), "rectangle")
    require(bool(reduce_word(w)) == (a*b > 0), "collapsed sides")
    cells = set(product(range(x[i], x[i]+a), range(x[j], x[j]+b)))
    for c in product(range(x[i]-1, x[i]+a+1), range(x[j]-1, x[j]+b+1)):
        require(flux(w, i, j, c) == int(c in cells), "rectangle flux")
    require(len(cells) == a*b, "area")
    if cells:
        links = Counter()
        for y, d, s in w:
            if d == i:
                links[y] += s
        for k in (2, 3, 4, 7):
            require(any(v % k for v in links.values()), "detect single link")
    return w


def check_insertion(i, j):
    """Include faces in a different parallel plane and all transverse directions."""
    w = rectangle(O, i, j, 3, 2)
    cells = tuple(product(range(3), range(2)))
    other = next(d for d in AXES if d not in (i, j))
    for u, v in product(range(-1, 4), range(-1, 3)):
        y = step(step(step(O, i, u), j, v), other, -4)
        for d in AXES:
            if d == i:
                continue
            face = rectangle(y, i, d, 1, 1)
            for c in cells:
                value = flux(face, i, j, c)
                require(value == int(d == j and c == (u, v)), "square flux")
                if c != (u, v):
                    for sign in (-1, 1):
                        require(flux(w, i, j, c) + sign*value == 1, "retained charge")


def transform(x, p, signs, offset):
    y = list(offset)
    for i in AXES:
        y[p[i]] += signs[i]*x[i]
    return tuple(y)


def mapped(w, p, signs, offset):
    for x, i, s in w:
        y, j = transform(x, p, signs, offset), p[i]
        yield (y if signs[i] == 1 else step(y, j, -1), j, signs[i]*s)


def frames():
    """Compare two constructions of the action on oriented words."""
    count = 0
    for p, signs in product(permutations(AXES), product((-1, 1), repeat=4)):
        origin = transform(ORIGIN, p, signs, ORIGIN)
        for i, j in permutations(AXES, 2):
            w = rectangle(ORIGIN, i, j, 2, 3)
            transformed = tuple(mapped(w, p, signs, ORIGIN))
            require(walk(origin, transformed) == origin, "reflected walk")
            # Independent reference reads transformed endpoints of each traversal.
            for (x, axis, s), (base, d, t) in zip(w, transformed, strict=True):
                ends = [transform(z, p, signs, ORIGIN) for z in (x, step(x, axis))]
                require(ends[::s] == [base, step(base, d)][::t], "pullback")
        count += 1
    require(count == 384, "hypercubic group")
    return count


# Finite checks in the quaternion subgroup of SU(2). A pair encodes ±1, ±i, ±j, ±k.
def mul(g, h):
    a, i = g
    b, j = h
    minus = (i == j != 0 or (i, j) in {(2, 1), (3, 2), (1, 3)})
    return (-a*b if minus else a*b, i ^ j)


def holonomy(w, field):
    g = (1, 0)
    for x, i, s in w:
        a, t = field.get((x, i), (1, 0))
        g = mul(g, (a*s if t else a, t))
    return g


def twists():
    count = 0
    for i, j in permutations(AXES, 2):
        w = rectangle(ORIGIN, i, j, 3, 2)
        field = {(x, d): (1, (n % 3)+1) for n, (x, d, _) in enumerate(w)}
        value = holonomy(w, field)
        for u, v in product(range(-1, 4), range(-1, 3)):
            c = ORIGIN[i]+u, ORIGIN[j]+v
            changed = {(x, d): (-a if d == i and x[i] == c[0] and x[j] <= c[1] else a, t)
                       for (x, d), (a, t) in field.items()}
            phase = -1 if flux(w, i, j, c) % 2 else 1
            require(holonomy(w, changed) == (phase*value[0], value[1]), "noncommuting twist")
            count += 1
    return count


def roots(x):
    return {x, *(step(x, i, -1) for i in AXES)}


def faces(region):
    bases = set().union(*(roots(x) for x in region))
    return tuple(rectangle(y, i, j, 1, 1) for y in sorted(bases) for i, j in PLANES)


def check_incidence():
    for i in AXES:
        hit = [p for p in faces([O]) if any(y == O and d == i for y, d, _ in p)]
        require(len(hit) == 6, "six incident plaquettes")
        for d in AXES:
            if i != d:
                for y in (O, step(O, d, -1)):
                    target = rectangle(y, i, d, 1, 1)
                    require(any({e[:2] for e in f} == {e[:2] for e in target} for f in hit),
                            "incident bases")
        require(sorted(s for f in hit for y, d, s in f if y == O and d == i)
                == [-1]*3 + [1]*3, "tilt exponents")
    for side in range(2, 6):
        load = Counter()
        for x, (i, j) in product(product(range(side), repeat=3), combinations(range(3), 2)):
            face = {(tuple(z % side for z in y), d) for y, d, _ in rectangle(x, i, j, 1, 1)}
            for e in face:
                load[e] += len(face)
        require(len(load) == 3*side**3 and all(n+1 <= 49 for n in load.values()), "torus load")


def finite_law(exterior):
    """Two-site center-valued analogue. Weights 2^score correspond to beta = log 2."""
    region = (O, step(O, 0))
    all_faces = faces(region)
    interior = tuple(product(region, AXES))
    outside = {(x, d): exterior(x, d) for f in all_faces for x, d, _ in f}
    through = tuple(f for f in all_faces if any((x, d) == (O, 0) for x, d, _ in f))
    weights, conditionals, stripped, tilted = {}, {}, {}, {}
    for bits in product((-1, 1), repeat=8):
        field = outside | dict(zip(interior, bits, strict=True))
        score = {f: prod(field[x, d] for x, d, _ in f) for f in all_faces}
        weights[bits] = Q(2)**sum(score.values())
        h = sum(score[f] for f in faces([O]))
        conditionals[bits] = Q(2)**h
        stripped[bits] = weights[bits] * Q(2)**(-h)
        tilted[bits] = weights[bits] * Q(2)**(-sum(score[f] for f in through))
    for tail in product((-1, 1), repeat=4):
        keys = [b for b in weights if b[4:] == tail]
        require(len({stripped[b] for b in keys}) == 1, "block Haar removal")
        z = sum(conditionals[b] for b in keys)
        mass = sum(weights[b] for b in keys)
        for b in keys:
            require(weights[b] == mass * Q(conditionals[b], z), "tower on point masses")
    for b in weights:
        require(tilted[b] == tilted[(-b[0],)+b[1:]], "incident tilt")
    require(sum(b[0]*t for b, t in tilted.items()) == 0, "tilted character")
    require(len(set(weights.values())) > 1 and len(through) == 6, "nontrivial test")
    return len(weights)


def replica_chain():
    """Enumerate a short two-replica expansion with biased, different exteriors.

    Each edge has weight 1 + t if neighboring spins agree, 1 otherwise.
    There are three interaction edges. Only the left endpoint is biased.
    """
    t = Q(1, 150)
    activity = (1+t)**2 - 1
    spins = tuple(product((-1, 1), repeat=4))
    signed, masses = Counter(), Counter()
    direct = mass = 0
    for x, y in product(spins, repeat=2):
        boundary = (2+x[0])*(3-y[0])
        contrast = (x[-1]-y[-1])*(2+x[0])
        u = tuple((1+t)**(int(x[i] == x[i+1])+int(y[i] == y[i+1])) - 1
                  for i in range(3))
        require(all(0 <= v <= activity for v in u), "activity")
        w = boundary*prod(1+v for v in u)
        direct += w*contrast
        mass += w
        for mask in range(8):
            weight = boundary*prod(v for i, v in enumerate(u) if mask & (1 << i))
            signed[mask] += weight*contrast
            masses[mask] += weight
    require(all(signed[m] == 0 for m in range(7)), "exchange cancellation")
    require(signed[7] == direct != 0 and sum(masses.values()) == mass, "restoration")
    require(0 < masses[7] <= activity**3*mass, "path weight")
    require(abs(direct) <= 6*masses[7], "contrast bound")
    return direct, mass


def geometry():
    for d, s, t in product(range(20), range(9), range(9)):
        r = max(0, d-t)
        n = max(0, r-s)//2
        require(d <= 2*n+s+t+1, "rounding")
        for q in (Q(1, 2), Q(2, 5)):
            require(q**(2*n+s+t+1) <= q**d, "exponential conversion")
    for r in range(13):
        for side in (2*(r+2), 2*(r+2)+1):
            box = range(-r-2, r+3)
            require((len({x % side for x in box}) == len(box)) == (side > 2*(r+2)),
                    "periodic aliasing")


def main():
    report = audit(Path(__file__).read_text(encoding="utf-8"))
    require(report == (0, 0, 0), "inexact syntax")
    constants()
    geometry()
    check_incidence()
    replica_chain()
    count = 0
    for i, j in permutations(AXES, 2):
        check_insertion(i, j)
        for a, b in product(range(6), repeat=2):
            check_rectangle(i, j, a, b)
            count += 1
    states = finite_law(lambda x, i: 1) + finite_law(lambda x, i: (-1 if (x[0]+i*x[2]) % 2 else 1))
    print("AST=(%d,%d,%d)" % report)
    print(f"{count} rectangles, {frames()} frames, {twists()} quaternion twists, {states} finite states")
    print("Exact rational enclosures, charge retention, incidence and conditional laws passed.")


if __name__ == "__main__":
    main()
