#!/bin/sh
# ocrpage.sh PDF OUTDIR PAGE : OCR one page, skip if already done
p=$(printf %04d "$3")
[ -s "$2/$p.txt" ] && exit 0
pdftoppm -r 200 -gray -f "$3" -l "$3" -png "$1" | tesseract - "$2/$p" -l eng >/dev/null 2>&1 || echo "page $3 failed" >&2
