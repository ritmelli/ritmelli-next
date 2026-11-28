#!/usr/bin/env bash
set -u
tool=$PWD/tools/mutation/mutate.py
git fetch -q origin refs/pull/100/head refs/pull/126/head
for spec in "p85 8ed49828e7c9212ec86bd1dd6b38e0200ea8b6d9 33cc5ff2827af84ebb43d70f8da252949b4ccd36" \
            "p126 b8f90c94b7ecdcba2d969722f3f149821e4eae35 30d217055350979382d4defba8570d3704a46d0a" \
            "p100 514d6943e277050300255ae6049a034061c85eec 3afe29cb32295f199b48b3ece3f36026f44a26c0"; do
  set -- $spec
  dir=$RUNNER_TEMP/$1
  git worktree add -q --detach "$dir" "$2"
  mkdir -p "$dir/tools/mutation"
  cp "$tool" "$dir/tools/mutation/mutate.py"
  : > "$dir/tools/mutation/equivalent.toml"
  (
    cd "$dir"
    uv sync --locked --compile-bytecode -q
    echo "== $1 head=${2:0:7} base=${3:0:7} src lines: $(git diff --numstat "$3" -- src | awk '{n+=$1+$2} END {print n+0}')"
    start=$(date +%s.%N)
    uv run python tools/mutation/mutate.py "$3" > "$RUNNER_TEMP/$1.out"
    code=$?
    end=$(date +%s.%N)
    cat "$RUNNER_TEMP/$1.out"
    echo "== $1 exit=$code survivors=$(grep -c . "$RUNNER_TEMP/$1.out") seconds=$(python -c "print(round($end-$start,1))")"
  )
done
