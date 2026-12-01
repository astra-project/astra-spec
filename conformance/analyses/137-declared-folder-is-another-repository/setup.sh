# stage is a repository of its own, with one commit.
git -C stage init --quiet
git -C stage add astra.yaml
git -C stage commit --quiet --message stage

# The analysis's repository commits astra.yaml alone, so stage stays
# outside it.
git init --quiet
git add astra.yaml
git commit --quiet --message files
