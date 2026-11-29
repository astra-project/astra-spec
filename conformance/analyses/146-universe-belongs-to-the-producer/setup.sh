git init --quiet
git add astra.yaml
git commit --quiet --message producer
first=$(git rev-parse HEAD)
cat > astra.yaml <<EOF
spec_version: "0.1.0"
analyses:
  previous: {path: ., commit: "$first"}
outputs:
  copy:
    type: data
    format: txt
    inputs: [previous.sample, stage.probe]
    recipe:
      command: cat {inputs} > '{output}'
universes:
  baseline: {decisions: {stage.method: a}}
  published: {analysis: previous, universe: baseline}
EOF
git add astra.yaml stage
git commit --quiet --message consumer
