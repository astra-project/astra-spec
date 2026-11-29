mkdir -p results/stage
cat > results/stage/astra.yaml <<'EOF'
spec_version: "0.1.0"
outputs:
  value:
    type: data
    format: txt
    recipe:
      command: echo sample > '{output}'
EOF
git init --quiet
git add --all
git commit --quiet --message files
