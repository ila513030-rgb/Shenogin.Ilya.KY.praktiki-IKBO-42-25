#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
exec python3 -m homework30.src.main "$@"
