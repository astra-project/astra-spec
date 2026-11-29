lib=$ASTRA_CASE_REMOTES/lib
git init --quiet "$lib"
cat > "$lib/astra.yaml" <<'EOF'
spec_version: "0.1.0"
analyses:
  parent: {path: ..}
EOF
git -C "$lib" add astra.yaml
git -C "$lib" commit --quiet --message lib

git init --quiet
git submodule add --quiet "file://$lib" lib
git add astra.yaml
git commit --quiet --message files
