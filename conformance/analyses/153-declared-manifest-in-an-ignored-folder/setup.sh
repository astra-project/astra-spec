# .gitignore ignores scratch/, so the one commit leaves the declared stage's
# manifest out: the file stays on disk, untracked and ignored.
printf 'scratch/\n' > .gitignore
git init --quiet
git add --all
git commit --quiet --message files
