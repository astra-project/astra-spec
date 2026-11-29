# The same repositories as case 039-submodule-declares-its-parent, validated
# from the submodule's checkout: the folder above lib/ holds an astra.yaml,
# but it is in another repository.
lib=$ASTRA_CASE_REMOTES/lib
git init --quiet "$lib.work"
cat > "$lib.work/astra.yaml" <<'EOF'
spec_version: "0.1.0"
analyses:
  parent: {path: ..}
EOF
git -C "$lib.work" add astra.yaml
git -C "$lib.work" commit --quiet --message lib
git clone --quiet --bare "$lib.work" "$lib"
rm -rf "$lib.work"

git init --quiet
git submodule add --quiet "file://$lib" lib
git add astra.yaml
git commit --quiet --message files
