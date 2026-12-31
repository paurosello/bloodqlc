#!/bin/sh
# Measure the local checkout in release mode.
set -eu
unset CDPATH BLOOD_DB

usage() {
    cat <<'EOF'
Usage: sh benchmarks/reproduce.sh [--full] [--live] [--specialized] [--sessions] [--out NEW_DIR]

Run the shared compiler suite on all engines and the shared SQLite queries.
  --live   Include PostgreSQL and MySQL queries in disposable local containers.
  --full   Run 40 compiler and 64 query samples instead of two per case.
  --specialized  Also run the engine-specific compiler, portable, SQLite and
                 copy probes. With --live, add the dialect-specific live tests.
  --sessions  Also run the Authors and AnomalyCo suites, fetching verified
              upstream fixtures when absent. Full mode can take over an hour.
  --out    Create NEW_DIR for the samples, summary.csv and run.txt.
           The default is a unique directory under benchmarks/local/.

Requires a Git checkout, Blood 0.0.28, Clang 16+ and Python 3.9+.
The first run may download locked Blood packages. Live tests require a local
Docker daemon with postgres:17-alpine and mysql:8.4 already installed.
EOF
}

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

mode=smoke
live=no
specialized=no
sessions=no
out=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --full) mode=full ;;
        --live) live=yes ;;
        --specialized) specialized=yes ;;
        --sessions) sessions=yes ;;
        --out)
            [ -n "${2:-}" ] && [ -z "$out" ] || fail 'Specify --out once with a new directory.'
            case "$2" in
                /*) out=$2 ;;
                -*) fail 'Expected a directory after --out.' ;;
                *) out=$PWD/$2 ;;
            esac
            shift ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 1 ;;
    esac
    shift
done

cd "$(dirname "$0")/.."
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' ||
    fail 'Python 3.9 or later is required.'
blood_version=$(blood --version)
case "$blood_version" in
    'blood 0.0.28'|'blood 0.0.28 '*) ;;
    *) fail "Use Blood 0.0.28 for these locked packages. Found $blood_version." ;;
esac
if [ "$live" = yes ]; then
    images=$(docker image inspect --format '{{.Id}}' "${BLOODQLC_PG_IMAGE:-postgres:17-alpine}" \
        "${BLOODQLC_MYSQL_IMAGE:-mysql:8.4}") ||
        fail 'Check the local Docker daemon and install both required images before using --live.'
fi

if [ "$mode" = full ]; then
    runs=40
    rounds=24
    copy_rounds=8
    live_rounds=64
else
    runs=2
    rounds=2
    copy_rounds=2
    live_rounds=2
fi

if [ -z "$out" ]; then
    mkdir -p benchmarks/local
    out=$(mktemp -d "$PWD/benchmarks/local/repro-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
else
    mkdir "$out" || fail 'Choose a new output directory under an existing parent.'
fi
printf 'Saving samples in %s\n' "$out" >&2
{
    printf 'mode=%s\nlive=%s\nsessions=%s\n' "$mode" "$live" "$sessions"
    printf 'specialized=%s\n' "$specialized"
    printf 'checkout='
    git rev-parse HEAD
    git status --short -- src cli workspace.blood package.blood package.lock examples/dialects tests/sqlite tests/docker \
        benchmarks/shared benchmarks/compiler benchmarks/engines benchmarks/summarize.py benchmarks/reproduce.sh
    printf '%s\n' "$blood_version"
    python3 --version
    uname -srm
    if [ "$live" = yes ]; then
        printf 'Docker image IDs in order (PostgreSQL, MySQL)\n%s\n' "$images"
    fi
} > "$out/run.txt"

# Build in private directories, including when a checkout already has a
# compiler binary or an active Blood store. No checked-in outputs are updated.
work=$(mktemp -d "${TMPDIR:-/tmp}/bloodqlc-repro.XXXXXX")
trap 'rm -rf "$work"' 0
trap 'exit 1' HUP INT TERM
work=$(cd "$work" && pwd -P)
mkdir "$work/compiler"
cp -R workspace.blood package.blood package.lock src cli "$work/compiler/"
(cd "$work/compiler" && blood pkg fetch && blood build --release -o ./bloodqlc)
compiler=$work/compiler/bloodqlc

python3 benchmarks/compiler/compare.py "$compiler" --shared --runs "$runs" \
    --command compile --command generate --command diff > "$out/shared-compiler.csv"
set -- "$compiler" "$live_rounds"
if [ "$live" = yes ]; then set -- "$@" --live; fi
sh benchmarks/shared/run.sh "$@" > "$out/shared.csv"
set -- "$out/shared-compiler.csv" "$out/shared.csv"
if [ "$specialized" = yes ]; then
    # The generated probes use independent temporary projects and share Blood's
    # package cache. Populate it from the exact manifests their driver copies.
    for package in examples/dialects tests/sqlite; do
        mkdir -p "$work/$package"
        cp "$package/package.blood" "$package/package.lock" "$work/$package/"
        (cd "$work/$package" && blood pkg fetch)
    done

    python3 benchmarks/compiler/compare.py "$compiler" --runs "$runs" \
        --command compile --command generate --command diff > "$out/compiler.csv"
    python3 benchmarks/engines/compare.py "$compiler" --runs "$rounds" > "$out/engines.csv"
    # Compare one row with four rows per statement using the same generator.
    python3 benchmarks/engines/compare.py "$compiler" --suite copy --runs "$copy_rounds" > "$out/copy.csv"
    set -- "$@" "$out/compiler.csv" "$out/engines.csv" "$out/copy.csv"
    if [ "$live" = yes ]; then
        sh benchmarks/engines/live.sh "$compiler" "$live_rounds" > "$out/live-a.csv"
        set -- "$@" "$out/live-a.csv"
        if [ "$mode" = full ]; then
            sh benchmarks/engines/live.sh "$compiler" "$live_rounds" > "$out/live-b.csv"
            set -- "$@" "$out/live-b.csv"
        fi
    fi
fi
python3 benchmarks/summarize.py "$@" > "$out/summary.csv"
printf 'Summary saved to %s/summary.csv\n' "$out"

if [ "$sessions" = yes ]; then
    # Keep staged upstream code, generated bindings and databases private.
    # sessions.py locates the runtime schemas relative to its own directory.
    suite=$work/authors
    study=$suite/anomalyco
    mkdir -p "$study/runner/src"
    cp benchmarks/*.blood benchmarks/*.sql benchmarks/package.lock benchmarks/sqlc.yaml \
        benchmarks/sessions.py "$suite/"
    cp benchmarks/anomalyco/*.sql benchmarks/anomalyco/workspace.blood \
        benchmarks/anomalyco/package.lock benchmarks/anomalyco/sqlc.yaml \
        benchmarks/anomalyco/sources.lock benchmarks/anomalyco/prepare.sh "$study/"
    cp benchmarks/anomalyco/runner/package.blood "$study/runner/"
    cp benchmarks/anomalyco/runner/src/*.blood "$study/runner/src/"
    if [ -f benchmarks/anomalyco/schemas/crypt.sql ] &&
       [ -d benchmarks/anomalyco/runner/src/original ] && [ -d benchmarks/anomalyco/libs/sqlite ]; then
        cp -R benchmarks/anomalyco/libs benchmarks/anomalyco/schemas "$study/"
        cp -R benchmarks/anomalyco/runner/src/original "$study/runner/src/"
    else
        sh "$study/prepare.sh"
    fi
    (cd "$suite" && blood pkg fetch)
    (cd "$study" && blood pkg fetch)
    (cd "$suite" && "$compiler" generate && "$compiler" diff &&
        blood build --release compare.main -o "$work/authors-run")
    (cd "$study" && "$compiler" generate && "$compiler" diff &&
        blood build --release study.main -o "$work/study-run")
    set -- "$work/authors-run" --out "$out/sessions" --study "$work/study-run"
    if [ "$mode" = full ]; then
        set -- "$@" --session 120 --first 96 --portable 120 --memory 48 --file 8
    fi
    python3 "$suite/sessions.py" "$@"
    python3 benchmarks/summarize.py "$out/sessions/processes.csv" > "$out/sessions.csv"
    python3 benchmarks/crypt_results.py "$out/sessions/processes.csv" > "$out/crypt.csv"
    printf 'SQLite and Crypt comparisons saved to %s/sessions.csv and %s/crypt.csv\n' "$out" "$out"
fi
