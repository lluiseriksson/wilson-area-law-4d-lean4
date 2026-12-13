#!/usr/bin/env bash
# Compare fresh Lean output to the archived text. All writes go to private scratch space.
set -euo pipefail
export LC_ALL=C.UTF-8 GIT_OPTIONAL_LOCKS=0 LEAN_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
mode=${1:-all}
case "$mode" in
    signatures|axioms|kernel|all) ;;
    *) echo "Usage: $0 [signatures|axioms|kernel|all]" >&2; exit 2 ;;
esac
root=${SPINE_ROOT:-/srv/work/pc-main/eriksson-prog-spine}
export LEAN_SYSROOT="${LEAN_429_ROOT:-${ELAN_HOME:-$HOME/.elan}/toolchains/leanprover--lean4---v4.29.0-rc6}"
export PATH="$LEAN_SYSROOT/bin:$PATH"
test -x "$LEAN_SYSROOT/bin/lean"
lean --version | grep -F 'commit 00659f8e6071d7e46131ed643bf8003b99b044e9'
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT

compare_lean() {
    local expected="$1"
    shift
    lean "$@" </dev/null > "$temp/out"
    diff -u "$expected" "$temp/out"
    printf 'Matched %s\n' "$expected"
}

while read -r tag sha wt entry num q; do
    d="$root/$wt"
    git -C "$d" diff --exit-code "$sha" -- YangMills lean-toolchain lake-manifest.json lakefile.lean
    libs="$d/.lake/packages"
    test "$(git -C "$libs/mathlib" rev-parse HEAD)" = 07642720480157414db592fa85b626dafb71355b
    external=$(printf '%s:' "$libs"/*/.lake/build/lib/lean)
    export LEAN_PATH="$external$d/.lake/build/lib/lean"
    printf '%s  %s  %s modules  %s upstream queries\n' "$tag" "$entry" "$num" "$q"
    if [[ "$mode" == kernel || "$mode" == all ]]; then
        if [[ "$tag" == R10 ]]; then
            python3 -W error verify/build.py R10 "$temp/area" "$libs" "$d/.lake/build/lib/lean" > "$temp/build"
            diff -u verify/kernel/build-R10.log "$temp/build"
            export LEAN_PATH="$external$temp/area"
        fi
        compare_lean "verify/kernel/$tag.txt" --run verify/kernel/Replay.lean "$entry" "verify/oracles/$tag.lean"
        if [[ "$tag" == R7 ]]; then
            LEAN_NUM_THREADS=1 xargs -n 3 leanchecker --verbose <verify/kernel/R7.modules >"$temp/r7.out"
            diff -u <(sort verify/kernel/R7-replay.txt) <(sort "$temp/r7.out")
        fi
    fi
    if [[ "$mode" == signatures || "$mode" == all ]]; then
        for folder in signatures support definitions; do
            compare_lean "verify/$folder/$tag.txt" "verify/$folder/$tag.lean"
        done
        compare_lean "verify/definitions/$tag.names" --run verify/definitions/Constants.lean "verify/signatures/$tag.lean"
        if [[ "$tag" == R10 ]]; then
            compare_lean verify/support/Transfer.txt verify/support/Transfer.lean
            compare_lean verify/Joint.txt verify/Joint.lean
        fi
    fi
    if [[ "$mode" == axioms || "$mode" == all ]]; then
        compare_lean "verify/oracles/$tag.txt" "verify/oracles/$tag.lean"
        if [[ "$tag" == R10 ]]; then
            compare_lean verify/oracles/Transfer.txt verify/oracles/Transfer.lean
        fi
    fi
done <verify/revisions.tsv
