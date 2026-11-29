# .gitignore ignores .venv/, so the one commit leaves the package's example
# manifest out: the file stays on disk, untracked and ignored.
mkdir -p .venv/lib/python3.12/site-packages/some_pkg/examples
cp astra.yaml .venv/lib/python3.12/site-packages/some_pkg/examples/astra.yaml
printf '.venv/\n' > .gitignore
git init --quiet
git add --all
git commit --quiet --message files
