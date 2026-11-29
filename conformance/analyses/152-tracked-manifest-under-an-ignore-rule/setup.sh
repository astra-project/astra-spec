# The first commit holds drafts/Model.Fit/astra.yaml. The second adds a
# .gitignore that names drafts/: an ignore rule applies to untracked files
# only, so the manifest stays tracked.
git init --quiet
git add --all
git commit --quiet --message files
printf 'drafts/\n' > .gitignore
git add .gitignore
git commit --quiet --message ignore
