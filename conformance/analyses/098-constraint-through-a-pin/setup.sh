# The remote stage is a bare repository with one commit, S, which holds
# stage's astra.yaml: decision2, output3, built per universe, and the
# universe v1.
stage=$ASTRA_CASE_REMOTES/stage
mkdir "$stage.work"
cat > "$stage.work/astra.yaml" <<'EOF'
spec_version: "0.1.0"
decisions:
  decision2:
    options:
      a: {}
      b: {}
outputs:
  output3:
    type: data
    format: csv
    decisions: [decision2]
    recipe:
      command: python make.py '{decisions.decision2}' '{output}'
universes:
  v1:
    decisions: {decision2: a}
EOF
git -C "$stage.work" init --quiet
git -C "$stage.work" add astra.yaml
git -C "$stage.work" commit --quiet --message S
git -C "$stage.work" tag S
git clone --quiet --bare "$stage.work" "$stage"
rm -rf "$stage.work"

# One commit holds every file, with astra.yaml declaring stage by its URL
# and S.
commit=$(git -C "$stage" rev-parse S)
sed -e "s|@url:stage@|file://$stage|" -e "s|@commit:S@|$commit|" \
  astra.yaml > astra.yaml.new
mv astra.yaml.new astra.yaml
git init --quiet
git add --all
git commit --quiet --message files
