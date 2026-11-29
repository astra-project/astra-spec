git init --quiet
git add astra.yaml stage
git commit --quiet --message "define the producer"
built=$(git rev-parse HEAD)

# The first record and its bytes are at the root under the alias calibration.
mkdir -p .astra/records/original results/original
echo a > results/original/calibration.sample.txt
cat > .astra/records/original/calibration.sample.json <<EOF
{
  "spec_version": "0.1.0", "address": "calibration.sample#original",
  "content_hash": "sha256:87428fc522803d31065e7bce3cf03fe475096631e5e07bbd7a0fde60c4cf25c7", "size": 2,
  "generated_by": {
    "commit": "$built", "environment": {"iri": "urn:example:posix"},
    "runner": {"id": "example", "version": "1"}
  }
}
EOF
git add .astra results
git commit --quiet --message "record at the root under the calibration alias"
old=$(git rev-parse HEAD)

# The next commit has a local record. Obsolete bytes at the old location
# make a reader that mixes the two layouts fail.
mkdir -p stage/.astra/records/original stage/results/original
cp results/original/calibration.sample.txt stage/results/original/sample.txt
sed 's/calibration\.sample#original/sample#original/' .astra/records/original/calibration.sample.json \
  > stage/.astra/records/original/sample.json
echo obsolete > results/original/calibration.sample.txt
git add stage results
git commit --quiet --message "record in the stage"
new=$(git rev-parse HEAD)

# Both inputs now exist only in git, each at its own pinned commit.
git rm -qr .astra results stage
cat > astra.yaml <<EOF
spec_version: "0.1.0"
analyses:
  earlier: {path: ., commit: "$old"}
  later: {path: ., commit: "$new"}
universes:
  earlier_original: {analysis: earlier, universe: original}
  later_original: {analysis: later, universe: original}
outputs:
  replay:
    type: data
    format: txt
    inputs: [earlier.stage.sample#earlier_original, later.stage.sample#later_original]
    recipe:
      command: cat {inputs} > '{output}'
EOF
git add astra.yaml
git commit --quiet --message "read both snapshots"
