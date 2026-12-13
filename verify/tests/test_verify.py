from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path

import pytest

import verify_zero_float as v


@pytest.mark.parametrize("snippet, expected", [
    ("a=1.5", (1, 0, 0)), ("z=2j", (1, 0, 0)), ("n/=d", (0, 1, 0)),
    ("x/y", (0, 1, 0)), ("x//y", (0, 0, 0)), ("float(x)", (0, 0, 1)),
    ("complex(1)", (0, 0, 1)), ("Q.from_float(x)", (0, 0, 1)),
    ("Q(7, 3)", (0, 0, 0)),
])
def test_ast_alarm(snippet, expected):
    assert v.audit(snippet) == expected


def test_audited_source():
    assert v.audit(Path(v.__file__).read_text()) == (0, 0, 0)


@pytest.mark.parametrize("x", [2, Q(393, 392), Q(5, 2)])
def test_nested_enclosures(x):
    low, high = v.log_bounds(x, 6)
    l2, h2 = v.log_bounds(x, 10)
    assert 0 < low < l2 < h2 < high


@pytest.mark.parametrize("x,n", [(0, 4), (1, 4), (2, 0), (2, -3)])
def test_invalid_enclosure(x, n):
    with pytest.raises(AssertionError):
        v.log_bounds(x, n)


def test_constants():
    rho, q = v.constants()
    assert Q(38, 100) < rho < Q(39, 100)
    assert q**6 < Q(1, 180**6)
    assert 196*(Q(393, 392) - 1) == Q(1, 2)
    assert 196*(Q(394, 392) - 1) > Q(1, 2)


def test_zero_depth_and_embedding():
    v.geometry()


@pytest.mark.parametrize("i,j", tuple(permutations(range(4), 2)))
def test_deletion_and_area(i, j):
    v.check_insertion(i, j)
    for a, b in ((0, 0), (1, 0), (0, 5), (7, 1), (4, 4), (2, 3)):
        v.check_rectangle(i, j, a, b)
    assert len(v.rectangle(v.O, i, j, 7, 1)) == len(v.rectangle(v.O, i, j, 4, 4)) == 16


@pytest.mark.parametrize("i,j,a,b", [(2, 2, 1, 1), (0, 4, 1, 1), (1, 2, -1, 3), (0, 1, 2, -1)])
def test_bad_rectangles(i, j, a, b):
    with pytest.raises(AssertionError):
        v.rectangle(v.O, i, j, a, b)


def test_reflection_requires_base_correction():
    w = v.rectangle(v.O, 3, 0, 1, 1)
    p, signs = (0, 1, 2, 3), (1, 1, 1, -1)
    correct = list(v.mapped(w, p, signs, v.O))
    assert correct[0] == ((0, 0, 0, -1), 3, -1)
    correct[0] = (v.O, 3, -1)
    with pytest.raises(AssertionError, match="broken path"):
        v.walk(v.O, correct)


def test_order_of_noncommuting_links():
    w = v.rectangle(v.O, 0, 1, 1, 1)
    f = {l[:2]: (1, i) for l, i in zip(w, (1, 2, 3, 0), strict=True)}
    assert v.holonomy(w, f) == (1, 0)
    assert v.holonomy((w[1], w[0], *w[2:]), f) == (-1, 0)


def test_quaternion_law():
    q = tuple(product((-1, 1), range(4)))
    for a, b, c in product(q, repeat=3):
        assert v.mul(v.mul(a, b), c) == v.mul(a, v.mul(b, c))
    assert v.twists() == 240


def test_frames():
    assert v.frames() == 384


def test_roots_and_incidence():
    assert len(v.roots(v.O)) == 5
    assert len(v.faces([v.O])) == 30
    assert len(v.faces([v.O, v.step(v.O, 1)])) == 54
    v.check_incidence()


@pytest.mark.parametrize("k", [0, 1, 2])
def test_tower_and_tilt(k):
    assert v.finite_law(lambda x, i: (-1 if (x[k]+x[3]*i) % 2 else 1)) == 256


def test_replica_cancellation():
    correlation, mass = v.replica_chain()
    assert 0 < correlation < mass


def test_every_single_link_phase_is_needed():
    w = v.rectangle(v.O, 0, 1, 1, 1)
    assert v.flux(w, 0, 1, (0, 0)) == 1
    assert v.flux(w + w, 0, 1, (0, 0)) % 2 == 0
    assert v.flux(w + w, 0, 1, (0, 0)) % 3 != 0
