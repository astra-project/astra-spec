git init --quiet
git add astra.yaml
git commit --quiet --message parent

lib=$ASTRA_CASE_REMOTES/lib
git init --quiet "$lib"
echo 'spec_version: "0.1.0"' > "$lib/astra.yaml"
git -C "$lib" add astra.yaml
git -C "$lib" commit --quiet --message lib
git submodule add --quiet "file://$lib" lib
