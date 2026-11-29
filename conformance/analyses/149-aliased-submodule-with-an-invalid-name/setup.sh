upstream=$ASTRA_CASE_REMOTES/upstream
git init --quiet "$upstream"
echo 'spec_version: "0.1.0"' > "$upstream/astra.yaml"
git -C "$upstream" add astra.yaml
git -C "$upstream" commit --quiet --message upstream

git init --quiet
git submodule add --quiet "file://$upstream" vendor/model-fit
git add --all
git commit --quiet --message files
git submodule deinit --quiet --force vendor/model-fit
