#!/usr/bin/env bash
# Deterministic build/upload/tag step. Full workflow: internal/references/release.md.
set -eo pipefail

TEST_PYPI=false
SKIP_TAG=false
while [[ $# -gt 0 ]]; do
    case "$1" in
        --test) TEST_PYPI=true ;;
        --skip-tag) SKIP_TAG=true ;;
        --help|-h)
            echo "Usage: ./publish.sh [--test] [--skip-tag]"
            echo "Prepare and verify the release with codexspec:release first."
            exit 0 ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
    shift
done

ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$ROOT"
CHECK_ARGS=()
UPLOAD_ARGS=()
if $TEST_PYPI; then
    CHECK_ARGS+=(--test)
    UPLOAD_ARGS+=(--repository testpypi)
fi

STATE=$(uv run --locked python -m internal.release preflight "${CHECK_ARGS[@]}")
VERSION=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])' <<< "$STATE")
uv run --locked python internal/command_template_fragments.py --check-distribution
uv run --locked python -m internal.maintainer_doc_skills --check

# Retain each attempt's archives, including a failed/partial upload, for hash-based recovery.
if [[ -L dist || ( -e dist && ! -d dist ) ]]; then
    echo "dist must be a real directory" >&2
    exit 1
fi
mkdir -p dist
OUTPUT=$(mktemp -d "$ROOT/dist/release-$VERSION.XXXXXX")
echo "Release artifacts: $OUTPUT"
uv build --out-dir "$OUTPUT"
uv run --locked python -m internal.release artifacts "$OUTPUT"
uvx twine check "$OUTPUT"/*
CURRENT=$(uv run --locked python -m internal.release preflight "${CHECK_ARGS[@]}")
if [[ "$CURRENT" != "$STATE" ]]; then
    echo "Release source changed during build; inspect state before upload." >&2
    exit 1
fi
ONLINE=$(uv run --locked python -m internal.release verify-upload "$OUTPUT" "${CHECK_ARGS[@]}")
if ! python3 -c 'import json,sys; sys.exit(bool(json.load(sys.stdin)["present"]))' <<< "$ONLINE"; then
    echo "Published files already exist; use codexspec:release recovery with matching artifacts." >&2
    exit 1
fi
uvx twine upload "${UPLOAD_ARGS[@]}" "$OUTPUT"/*
ONLINE=$(uv run --locked python -m internal.release verify-upload "$OUTPUT" "${CHECK_ARGS[@]}")
if ! python3 -c 'import json,sys; sys.exit(not json.load(sys.stdin)["complete"])' <<< "$ONLINE"; then
    echo "Upload is not fully visible and hash-verified; retain $OUTPUT and resume verification." >&2
    exit 1
fi

if ! $TEST_PYPI && ! $SKIP_TAG; then
    # Recheck source/main/tag state after network/build operations, before publication.
    CURRENT=$(uv run --locked python -m internal.release preflight)
    if [[ "$CURRENT" != "$STATE" ]]; then
        echo "Release source changed; inspect state before tagging." >&2
        exit 1
    fi
    git tag "v$VERSION"
    git push origin "refs/tags/v$VERSION"
fi

echo "Package publication verified: $VERSION"
echo "Artifacts retained at: $OUTPUT"
echo "Continue GitHub Release and marketplace finalization with codexspec:release."
