"""Re-elaborate a complete archived project closure against external libraries only."""
import os
import re
import subprocess
import sys
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def dependencies(directory, entry):
    ordered = {}
    seen = set()

    def walk(name):
        if name in ordered:
            return
        if name in seen:
            raise ValueError(f'cyclic import {name}')
        seen.add(name)
        path = Path(name.replace('.', '/') + '.lean')
        text = (directory / path).read_text(encoding="utf-8")
        for dep in re.findall(r'^(?:public )?import (?:all )?([\w.]+)', text, re.M):
            if dep.startswith('YangMills.'):
                walk(dep)
            elif dep.split('.')[0] not in {'Mathlib', 'Lean', 'Std', 'Init', 'Batteries', 'Qq', 'Aesop'}:
                raise ValueError(f'unexpected dependency {dep}')
        ordered[name] = path

    walk(entry)
    return ordered


def build(tag, output, packages, previous=None):
    rows = (ROOT / 'verify/revisions.tsv').read_text().splitlines()
    entry, count = next(line.split()[3:5] for line in rows if line.split()[0] == tag)
    project = ROOT / 'lean' / tag
    output = Path(output).resolve()
    output.mkdir(exist_ok=False, parents=True)
    env = os.environ.copy()
    libs = sorted(Path(packages).resolve().glob('*/.lake/build/lib/lean'))
    if not any(lib.parents[3].name == 'mathlib' for lib in libs):
        raise ValueError('missing compiled Mathlib')
    env['LEAN_PATH'] = os.pathsep.join(map(str, [output, *libs]))
    modules = dependencies(project, entry)
    if len(modules) != int(count):
        raise ValueError('closure count mismatch')
    reused = 0
    if previous:
        if tag != "R10":
            raise ValueError("incremental mode is for R10 only")
        old = ROOT / 'lean/R9'
    for index, (name, path) in enumerate(modules.items(), 1):
        obj = output / path.with_suffix('.olean')
        obj.parent.mkdir(exist_ok=True, parents=True)
        if previous and (old / path).exists():
            if (old / path).read_bytes() != (project / path).read_bytes():
                raise ValueError(f'changed import {name}')
            shutil.copyfile(Path(previous) / path.with_suffix('.olean'), obj)
            reused += 1
            continue
        print(f'{index}/{count} {name}', flush=True)
        subprocess.run(['lean', '-o', obj, path], cwd=project, env=env, check=True)
    if previous and reused != 189:
        raise ValueError('unexpected import count')
    print(f'{tag} rebuilt {len(modules)-reused} project modules, reused {reused}')


if __name__ == '__main__':
    build(*sys.argv[1:])
