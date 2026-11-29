set -eu
read -r sample < "$1"
printf '%s %s\n' "$sample" "$2" > "$3"
