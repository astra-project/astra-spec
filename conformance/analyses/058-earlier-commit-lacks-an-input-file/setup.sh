# The first commit, C1, holds an astra.yaml at the top that declares stage,
# and stage/astra.yaml, which reads stage/data/input1.csv, but not the file.
git init --quiet
mv astra.yaml astra.yaml.final
cat > astra.yaml <<'EOF'
spec_version: "0.1.0"
analyses:
  stage:
    path: stage
EOF
git add astra.yaml stage/astra.yaml
git commit --quiet --message C1
git tag C1

# The second holds the rest, with astra.yaml declaring itself at C1.
commit=$(git rev-parse C1)
sed "s/@commit:C1@/$commit/" astra.yaml.final > astra.yaml
rm astra.yaml.final
git add --all
git commit --quiet --message files
