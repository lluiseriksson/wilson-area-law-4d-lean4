#!/usr/bin/env python3
"""Check archived artifacts offline. With --sources also verify Git objects at the four pins."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from build import dependencies
from verify_zero_float import audit, require

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / 'verify'
LEAN = ROOT / 'lean'
PINS = {
    'R7': '5a697c598955a5278d40a7cfa565efc472f2321c',
    'R8': 'a0fb0b002e97a92e221ccbe3a514d4f19bd7b685',
    'R9': '7388977fb9eb7d3e88564e8575c6c61f6210afcd',
    'R10': '654580a0da71e4f3247baea4caaa6422915f0113',
}
MATHLIB = '07642720480157414db592fa85b626dafb71355b'
EXTRA = {'lean-toolchain', 'lakefile.lean', 'lake-manifest.json', 'LICENSE'}
PREFIX = 'YangMills.OS.SpatialGraph.'
AXIOMS = ['propext', 'Classical.choice', 'Quot.sound']
DIAGNOSTICS = r'Warning|Overfull|Underfull|Missing character|^!|Error:'
READOUT = re.compile(r"^'([^']+)' depends on axioms: \[([^\]]+)\]\n", re.M)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return path.read_text(encoding="utf-8")


def pins():
    rows = [s.split('\t') for s in read(V/'revisions.tsv').splitlines()]
    require({r[0]:r[1] for r in rows} == PINS and len(rows) == 4, 'revision table')
    return rows


def artifacts():
    paths = [ROOT / f for f in ('Makefile', 'README.md', 'pytest.ini', 'STATEMENT_CONCORDANCE.md', 'LICENSE')]
    for top in (LEAN, V, ROOT/'paper'):
        for f in top.rglob('*'):
            rel = f.relative_to(top)
            if set(rel.parts).intersection({'.lake', '__pycache__', '.pytest_cache'}):
                continue
            require(not f.is_symlink(), f'symlink {f}')
            if f.is_file() and (top.name != 'paper' or f.name in {'main.log','main.tex','main.pdf'}):
                paths.append(f)
    return sorted(paths)


def manifest():
    return ''.join(f'{sha(f)}  {f.relative_to(ROOT).as_posix()}\n' for f in artifacts())


def command(*args):
    return subprocess.check_output(args, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))


def source_check(rows):
    parent = Path(os.environ.get('SPINE_ROOT', '/srv/work/pc-main/eriksson-prog-spine'))
    repo = Path(os.environ.get('SPINE_REPO', parent / rows[-1][2]))
    total = 0
    starts = {'R7':'Full strong-coupling', 'R8':'Finite-region DLR equations',
              'R9':'Hypercubic symmetry', 'R10':'Rectangular Wilson-loop'}
    stops = {'R9':starts['R7'], 'R10':starts['R9']}
    previous = None
    for tag, commit, _, entry, _, _ in rows:
        def git(*args):
            return command('git', '-C', repo, *args)
        if previous:
            require(git('rev-parse', commit+'^').decode().strip() == previous, 'commit ancestry')
        previous = commit
        objects = {}
        for record in git('ls-tree','-rz',commit,'--','YangMills',*sorted(EXTRA)).split(b'\0'):
            if record:
                info, key = record.split(b'\t', 1)
                objects[key.decode()] = info.split()[-1].decode()
        directory = LEAN/tag
        for path in [*dependencies(directory,entry).values(), *map(Path, sorted(EXTRA))]:
            data = (directory/path).read_bytes()
            git_hash = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
            require(objects[str(path)] == git_hash, f'Git mismatch {tag}/{path}')
            total += 1
        global_query = git('show', commit+':oracle_check.lean').decode()
        start = global_query.index('-- '+starts[tag])
        end = global_query.index('-- '+stops[tag], start) if tag in stops else len(global_query)
        query = 'import '+entry+'\n'+global_query[start:end].rstrip()+'\n'
        require(query == read(V/'oracles'/f'{tag}.lean'), f'upstream oracle {tag}')
        changed = git('diff','--name-only',commit+'^',commit,'--','YangMills/*.lean').decode().splitlines()
        require(set(changed) <= {str(v) for v in dependencies(directory,entry).values()}, 'missing diff')
        if tag == 'R7':
            mods = [p[:-5].replace('/', '.') for p in changed]
            require(mods == read(V/'kernel/R7.modules').splitlines(), 'historical R7 replay list')
    print(f'Git verified {total} blobs, four focused queries and three parent links')


def queries(folder, tag, entry, directive):
    text = read(V/folder/(tag+'.lean'))
    require(text.splitlines()[0] == 'import '+entry, f'{folder} {tag} import')
    names = re.findall('^'+re.escape(directive)+r' (\S+)$',text,re.M)
    require(names and len(set(names)) == len(names), f'empty or repeated queries {tag}')
    require(len(names) == len(re.findall(r'^#', text, re.M)), f'unexpected command {folder} {tag}')
    out = read(V/folder/(tag+'.txt'))
    require(out and not re.search(r'error:|warning:|sorryAx|declaration uses',out), f'diagnostic {tag}')
    return names, out


def axioms(text, names):
    matches = list(READOUT.finditer(text))
    require(''.join(m[0] for m in matches) == text, 'unexpected axiom text')
    require([m[1] for m in matches] == names, 'axiom order')
    result = {}
    for m in matches:
        require([x.strip() for x in m[2].split(',')] == AXIOMS, 'axioms of '+m[1])
        result[m[1]] = 1 + text.count('\n', 0, m.start())
    return result


def signatures(text, names):
    headers = list(re.finditer(r'^(YangMills\.\S+?)(?:\.\{[^}]*\})?(?= )',text,re.M))
    require([m[1] for m in headers] == names, 'signature order')
    offsets = [m.start() for m in headers]+[len(text)]
    return {m[1]:(1+text.count('\n',0,m.start()), text[m.start():offsets[i+1]])
            for i,m in enumerate(headers)}


def closure(tag, entry, num, count):
    directory = LEAN/tag
    modules = dependencies(directory,entry)
    require(len(modules) == int(num), 'import count '+tag)
    archived = {str(f.relative_to(directory)) for f in directory.rglob('*')
                if f.is_file() and '.lake' not in f.parts}
    require(archived == {str(f) for f in modules.values()} | EXTRA, 'unexpected files '+tag)
    require(read(directory/'lean-toolchain').strip() == 'leanprover/lean4:v4.29.0-rc6', 'toolchain')
    libs = json.loads(read(directory/'lake-manifest.json'))['packages']
    require([lib['rev'] for lib in libs if lib['name']=='mathlib'] == [MATHLIB], 'mathlib pin')
    lines = read(V/'kernel'/f'{tag}.txt').splitlines()
    require(lines[0] == f'Lean 4.29.0-rc6 {entry}', 'Lean audit '+tag)
    require(re.fullmatch(fr'{count} required theorems, {num} modules, [1-9]\d+ declarations',lines[1]),
            'audit header '+tag)
    require(lines[2] == 'axioms: '+', '.join(AXIOMS), 'closure axioms')
    if tag == 'R10':
        require(lines.pop(3) == 'kernel replay: 5347 distinct constants, 12 unsafe/partial skipped',
                'kernel replay')
    require(lines[3:] == sorted(modules), 'Lean and source import closures disagree '+tag)
    if tag in ('R8','R9'):
        for p in modules.values():
            require((directory/p).read_bytes() == (LEAN/'R10'/p).read_bytes(), 'cumulative import '+str(p))
    return modules


def declarations(tag, modules):
    """The named project theorems in the paper have explicit namespace blocks."""
    result = {}
    for path in modules.values():
        if path.parent.as_posix() != 'YangMills/OS':
            continue
        scope = []
        for i, line in enumerate(read(LEAN/tag/path).splitlines(),1):
            if match := re.match(r'^namespace (\S+)',line):
                scope.append(match[1])
            elif re.match(r'^end\s+\S+',line) and scope:
                scope.pop()
            elif match := re.match(r'^theorem (\S+)',line):
                result['.'.join(scope+[match[1]])] = f'{path}:{i}'
    return result


def pdf_and_tex():
    paper = ROOT/'paper'
    tex, log = read(paper/'main.tex'), read(paper/'main.log')
    require(not re.search(DIAGNOSTICS,log,re.M), 'TeX diagnostics')
    require('Output written on main.pdf (22 pages,' in log, 'page count in log')
    pdf = command('pdftotext','-layout',paper/'main.pdf','-').decode()
    pages = [s for s in pdf.split('\f') if s.strip()]
    require(len(pages)==22 and 'Lluís Eriksson' in pages[0], 'PDF length or author')
    require(not re.search(r'—|---|\\textemdash',tex.split(r'\end{abstract}')[0])
            and '—' not in pages[0], 'title or abstract dash')
    require('??' not in pdf and not re.search(r'[\x00-\x08\x0e-\x1f]',pdf), 'PDF text extraction')
    require(all(x in ' '.join(pdf.split()) for x in ('Weak coupling','Clay','continuum limit','Fröhlich','Spencer',
                                   'Osterwalder','Seiler','1974','1978','1982')), 'scope or references')
    refs = re.findall(r'\\bibitem\{(.*?)\}',tex)
    cites = {c for grp in re.findall(r'\\cite\{(.*?)\}',tex) for c in grp.split(',')}
    require(len(refs)==15 and set(refs)==cites, 'citation coverage')
    results = re.findall(r'^\\result\{(\w+)\}\{([^}]+)\}\{([^}]+)\}',tex,re.M)
    require(len(results)==35 and len({row[1] for row in results})==35, 'theorem count')
    for n,(tag,stem,heading) in enumerate(results,1):
        printed = f'Theorem {n} {heading}. [{tag}]'
        hits = [j for j,page in enumerate(pages,1) if printed in ' '.join(page.split())]
        require(len(hits)==1, 'PDF heading '+printed)
        yield n,tag,stem,hits[0]


def concordance():
    results = list(pdf_and_tex())
    index = {}
    for tag, commit, _, entry, num, count in pins():
        modules = closure(tag,entry,num,count)
        locations = declarations(tag, modules)
        names, out = queries('oracles',tag,entry,'#print axioms')
        require(len(names)==int(count), 'oracle count')
        ax = axioms(out,names)
        full, types = queries('support',tag,entry,'#check')
        require(full == names, 'support names')
        support = signatures(types,full)
        primary, text = queries('signatures',tag,entry,'#check')
        sig = signatures(text,primary)
        require([n.removeprefix(PREFIX).removeprefix('Thermo.') for n in primary] ==
                [stem for _,t,stem,_ in results if t==tag], 'theorem order '+tag)
        for name,(line,block) in sig.items():
            require(block == support[name][1], 'full type '+name)
            require(name in locations, 'declaration '+name)
            stem = name.removeprefix(PREFIX).removeprefix('Thermo.')
            index[tag,stem] = (commit,locations[name],name,line,ax[name])
        defs, text = queries('definitions',tag,entry,'#print')
        printed = re.findall(r'^(?:@\[[^]]+\] )?(?:def|structure|theorem|inductive|class|opaque) '
                             r'(YangMills\.\S+?)(?:\.\{[^}]*\})? ',text,re.M)
        require(defs==printed, 'definition readouts '+tag+' '+str(set(defs)^set(printed)))
        used = read(V/'definitions'/(tag+'.names')).splitlines()
        require(used and set(used) <= set(defs), 'unprinted type constants '+tag)
        print(f'{tag}  {num} modules  {len(primary)} primary signatures  {count} axiom reports  '
              f'{len(defs)} printed constants')
    lines = []
    for n,tag,stem,page in results:
        pin, path, name, sig, ax = index[tag,stem]
        lines.append(f'| {n} | {page} | {tag} | `{pin[:7]}` | `{path}` | `{name}` | {sig} | {ax} |')
    return '\n'.join(lines)


def supplements():
    entry = pins()[-1][3]
    names, out = queries('oracles','Transfer',entry,'#print axioms')
    require(len(axioms(out,names))==30, 'transfer support')
    checks, text = queries('support','Transfer',entry,'#check')
    require(checks==names and len(signatures(text,checks))==30, 'transfer signatures')
    extra = read(V/'Joint.txt')
    require(extra.startswith('WilsonReview.commonLaw ') and all(x in extra for x in (
        'EuclideanOS','Exhausts','DLR','Hypercubic','areaFactor','covarianceℂ','Limit hb id μ')),
        'same-law corollary')
    axioms(extra[extra.index("'WilsonReview."):], ['WilsonReview.commonLaw'])
    historical = read(V/'kernel/R7.modules').splitlines()
    require(len(historical)==15 and sorted('replaying '+m for m in historical) ==
            sorted(read(V/'kernel/R7-replay.txt').splitlines()), 'R7 replay')
    fresh = read(V/'kernel/build-R10.log').splitlines()
    require(fresh[-1]=='R10 rebuilt 9 project modules, reused 189' and len(fresh)==10, 'R10 build')
    new = set(dependencies(LEAN/'R10',entry)) - set(dependencies(LEAN/'R9',pins()[2][3]))
    require(set(s.split()[1] for s in fresh[:-1])==new, 'R10 module list')
    require(audit(read(V/'verify_zero_float.py'))==(0,0,0), 'exact verifier AST')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',action='store_true',help='compare with upstream Git objects')
    args = parser.parse_args()
    require(read(ROOT/'SHA256SUMS') == manifest(), 'manifest digest or inventory mismatch')
    guide = read(ROOT/'STATEMENT_CONCORDANCE.md')
    require('Published release v1.0.0' in guide and all(pin in guide for pin in PINS.values()),
            'review status or source pins')
    require(all(sha(ROOT/f) in guide for f in ('paper/main.tex','paper/main.pdf',
            'verify/verify_zero_float.py','verify/tests/test_verify.py')), 'review fingerprints')
    require(guide.split('<!-- rows -->\n')[1].split('\n<!-- end rows -->')[0].split('\n',2)[2] == concordance(),
            'review concordance')
    supplements()
    if args.sources:
        source_check(pins())
    print('Verified 35 theorem rows, 22 PDF pages, supplementary evidence and SHA256SUMS')


if __name__ == '__main__':
    main()
