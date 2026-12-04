#!/usr/bin/env bash
# Downloads the Kaggle datasets into ./data with the file names the games expect.
#
# Needs the Kaggle CLI (pip install kaggle) and an API token:
#   Kaggle -> Settings -> API -> Create New Token -> ~/.kaggle/kaggle.json (chmod 600)
#   or export KAGGLE_USERNAME / KAGGLE_KEY (this is what CI will use).
# For the two competitions you must click "Join Competition" / accept the rules once on the website.
set -euo pipefail

DATA_DIR="${1:-data}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DATA_DIR"

fetch_competition() {   # $1 = competition slug, $2 = file in zip, $3 = target name
    kaggle competitions download -c "$1" -p "$TMP/$1" --quiet
    unzip -o -q "$TMP/$1/$1.zip" -d "$TMP/$1"
    cp "$TMP/$1/$2" "$DATA_DIR/$3"
    echo "ok  $3"
}

fetch_dataset() {       # $1 = owner/dataset, $2 = file in dataset, $3 = target name
    local dir="$TMP/${1//\//_}"
    kaggle datasets download -d "$1" -p "$dir" --unzip --quiet
    cp "$dir/$2" "$DATA_DIR/$3"
    echo "ok  $3"
}

fetch_competition titanic           train.csv                 titanic.csv
fetch_competition spaceship-titanic train.csv                 spaceship_titanic.csv
fetch_dataset uciml/mushroom-classification mushrooms.csv     mushrooms.csv
fetch_dataset mylesoneill/game-of-thrones   character-predictions.csv got_characters.csv

python -m survive_ml.data.hogwarts --out "$DATA_DIR/hogwarts.csv"
