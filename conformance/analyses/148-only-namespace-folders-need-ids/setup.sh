cd Survey-Checkout
mkdir -p results/Old-Run
cp astra.yaml results/Old-Run/astra.yaml
git init --quiet
git add --all
git commit --quiet --message files
