git init --quiet
git add --all
git commit --quiet --message stage
first=$(git rev-parse HEAD)
cat >> astra.yaml <<EOF
analyses:
  stage: {path: stage, commit: "$first"}
EOF
git add astra.yaml
git commit --quiet --message alias
