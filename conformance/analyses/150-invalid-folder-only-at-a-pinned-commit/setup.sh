git init --quiet
git add --all
git commit --quiet --message original
original=$(git rev-parse HEAD)

git mv old-stage old_stage
cat >> astra.yaml <<EOF
analyses:
  previous: {path: ., commit: "$original"}
EOF
git add astra.yaml
git commit --quiet --message renamed
