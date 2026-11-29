git init --quiet
git add astra.yaml
# Put both spellings in a Git tree even on a case-insensitive checkout.
manifest=$(echo 'spec_version: "0.1.0"' | git hash-object -w --stdin)
git -c core.ignoreCase=false update-index --add \
    --cacheinfo "100644,$manifest,stages/Fit/one/astra.yaml" \
    --cacheinfo "100644,$manifest,stages/fit/two/astra.yaml"
git commit --quiet --message stages
snapshot=$(git rev-parse HEAD)

git rm --quiet --cached -r stages
cat > astra.yaml <<EOF
spec_version: "0.1.0"
analyses:
  previous: {path: ., commit: "$snapshot"}
EOF
git add astra.yaml
git commit --quiet --message consumer
