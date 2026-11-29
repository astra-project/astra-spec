lib=$ASTRA_CASE_REMOTES/lib
git init --quiet "$lib.work"
mkdir "$lib.work/inner"
echo 'spec_version: "0.1.0"' > "$lib.work/astra.yaml"
cat > "$lib.work/inner/astra.yaml" <<'EOF'
spec_version: "0.1.0"
decisions:
  method: {options: {a: {}, b: {}}}
EOF
git -C "$lib.work" add astra.yaml inner
git -C "$lib.work" commit --quiet --message "inner exists"
git clone --quiet --bare "$lib.work" "$lib"
rm -rf "$lib.work"

git init --quiet
git submodule add --quiet "file://$lib" lib
git add astra.yaml stage
git commit --quiet --message "pin inner"

# The parent still records the commit with inner/astra.yaml.
git -C lib rm --quiet inner/astra.yaml
git -C lib commit --quiet --message "remove inner"
