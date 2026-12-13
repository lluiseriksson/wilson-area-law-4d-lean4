"""Fault injection for the offline evidence checks. Only temporary files are written."""
from pathlib import Path

import pytest

import check_package as package


@pytest.mark.parametrize('bad', [
    'sorryAx', 'propext, Classical.choice', 'propext, Classical.choice, Quot.sound, Extra',
    'Classical.choice, propext, Quot.sound',
])
def test_unexpected_axiom_report(bad):
    with pytest.raises(AssertionError, match='axioms of'):
        package.axioms(f"'A' depends on axioms: [{bad}]\n", ['A'])


def test_wrapped_report_and_offsets():
    text = "'A' depends on axioms: [propext, Classical.choice,\n Quot.sound]\n"
    both = text + text.replace("'A'", "'B'")
    assert package.axioms(both, ['A', 'B']) == {'A': 1, 'B': 3}
    with pytest.raises(AssertionError, match='order'):
        package.axioms(both, ['B', 'A'])
    with pytest.raises(AssertionError, match='unexpected'):
        package.axioms(both + 'diagnostic\n', ['A', 'B'])


def test_universe_and_multiline_type():
    first = 'YangMills.A.{u_1} (X : Type u_1) :\n  True\n'
    second = 'YangMills.B : True\n'
    names = ['YangMills.A', 'YangMills.B']
    results = package.signatures(first+second, names)
    assert results == {names[0]: (1, first), names[1]: (3, second)}
    with pytest.raises(AssertionError, match='order'):
        package.signatures(first, names)


def test_missing_import_and_cycle(tmp_path):
    directory = tmp_path / 'YangMills'
    directory.mkdir()
    (directory/'Example.lean').write_text('import Mathlib\npublic import YangMills.Middle\n')
    with pytest.raises(FileNotFoundError):
        package.dependencies(tmp_path, 'YangMills.Example')
    (directory/'Middle.lean').write_text('import all YangMills.Example\n')
    with pytest.raises(ValueError, match='cyclic import'):
        package.dependencies(tmp_path, 'YangMills.Example')
    (directory/'Middle.lean').write_text('import UnpinnedLibrary\n')
    with pytest.raises(ValueError, match='unexpected dependency'):
        package.dependencies(tmp_path, 'YangMills.Example')


def test_closure_order_and_duplicate_imports(tmp_path):
    directory = tmp_path / 'YangMills'
    directory.mkdir()
    (directory/'Example.lean').write_text('import YangMills.A\nimport YangMills.B\n')
    (directory/'A.lean').write_text('import YangMills.B\n')
    (directory/'B.lean').write_text('import Mathlib\n')
    graph = package.dependencies(tmp_path, 'YangMills.Example')
    assert list(graph) == ['YangMills.B', 'YangMills.A', 'YangMills.Example']
    assert graph['YangMills.B'] == Path('YangMills/B.lean')


def test_digest_changes_with_content(tmp_path, monkeypatch):
    subject = tmp_path / 'subject'
    subject.write_bytes(b'claim\n')
    monkeypatch.setattr(package, 'ROOT', tmp_path)
    monkeypatch.setattr(package, 'artifacts', lambda: [subject])
    good = package.manifest()
    assert good.endswith('  subject\n')
    subject.write_bytes(b'claim')
    assert package.manifest() != good
