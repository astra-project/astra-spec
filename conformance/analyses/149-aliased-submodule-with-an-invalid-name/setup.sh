upstream=$ASTRA_CASE_REMOTES/upstream
git init --quiet "$upstream.work"
echo 'spec_version: "0.1.0"' > "$upstream.work/astra.yaml"
git -C "$upstream.work" add astra.yaml
git -C "$upstream.work" commit --quiet --message upstream
git clone --quiet --bare "$upstream.work" "$upstream"
rm -rf "$upstream.work"

git init --quiet
git submodule add --quiet "file://$upstream" vendor/model-fit
git add --all
git commit --quiet --message files
git submodule deinit --quiet --force vendor/model-fit
