#!/usr/bin/env bash
# Fetch every Mealime catalog listing page and keep only the recipe links.
set -u
out="$1"
mkdir -p "$out"
: > "$out/links.txt"
for p in $(seq 1 68); do
  curl -s --max-time 30 "https://www.mealime.com/recipes?page=$p" \
    | grep -o 'href="/recipes/[^"]*/[0-9]*"' \
    | sed -e 's/^href="//' -e 's/"$//' \
    | awk -v p="$p" '{print p "\t" $0}' >> "$out/links.txt"
  sleep 0.4
done
wc -l "$out/links.txt"
cut -f1 "$out/links.txt" | uniq -c | awk '$1!=24' | head
