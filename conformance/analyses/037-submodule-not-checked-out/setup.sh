# P0 supplies an input the submodule can read from a standalone checkout.
git init --quiet
git add astra.yaml sample.txt
git commit --quiet --message P0
parent_commit=$(git rev-parse HEAD)
git clone --quiet --bare . "$ASTRA_CASE_REMOTES/parent"

lib=$ASTRA_CASE_REMOTES/lib
git init --quiet "$lib"
cat > "$lib/astra.yaml" <<EOF
spec_version: "0.1.0"
analyses:
  parent: {url: "file://$ASTRA_CASE_REMOTES/parent", commit: "$parent_commit"}
decisions:
  method: {options: {cat: {}, sort: {}}}
outputs:
  sample:
    type: data
    format: txt
    inputs: [parent.source]
    decisions: [method]
    recipe:
      command: "'{decisions.method}' '{inputs.parent.source}' > '{output}'"
universes:
  original: {decisions: {method: cat}}
EOF
git -C "$lib" add astra.yaml
git -C "$lib" commit --quiet --message lib

# P1 pins the submodule. Its working tree is then removed.
git submodule add --quiet "file://$lib" vendor/lib
cat >> astra.yaml <<'EOF'
universes:
  original: {}
  release: {analysis: vendor.lib, universe: original}
outputs:
  result:
    type: data
    format: txt
    inputs: [vendor.lib.sample#release]
    recipe:
      command: cat '{inputs.vendor.lib.sample#release}' > '{output}'
EOF
git add astra.yaml
git commit --quiet --message P1
git submodule deinit --quiet --force vendor/lib
