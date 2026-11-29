git init --quiet
git add astra.yaml
git commit --quiet --message parent

lib=$ASTRA_CASE_REMOTES/lib
git init --quiet "$lib.work"
echo 'spec_version: "0.1.0"' > "$lib.work/astra.yaml"
git -C "$lib.work" add astra.yaml
git -C "$lib.work" commit --quiet --message lib
git clone --quiet --bare "$lib.work" "$lib"
rm -rf "$lib.work"
git submodule add --quiet "file://$lib" lib
