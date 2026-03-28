### Book of knowlodge is a yu-gi-oh playable hand simulator

## Install
After installing python (3.14+ recommended)
- Open terminal (powersheel / terminal / git bash ...):
    pip3.exe install diskcache

## Use with command line
# Example:
python3 proba.py --file mitsuVision.json
→ process stats on data/mitsuVision.json

python3 proba.py --compare mitsu
→ process stats on all files in data/ with "mitsu" in their name (case-sensitive)

# Special card:

Card name with special effet:
    - "SP:greed": free  2 drawn (approximate extrav or panteism for example)

# Cache gestion
BOK use internalm cache gestion, based on simulation parameter (not on param file name)  