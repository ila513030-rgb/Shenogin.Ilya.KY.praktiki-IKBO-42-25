"""CLI: преобразовать конфигурацию из stdin в JSON-файл."""

import argparse
import json
import sys
from pathlib import Path

from .translator import TranslationError, translate


def main(argv=None):
    """Прочитать stdin, обработать синтаксис и записать результат в JSON."""
    parser = argparse.ArgumentParser(
        description="Транслятор конфигураций, вариант №30"
    )
    parser.add_argument(
        "--output", required=True, type=Path,
        help="Путь к выходному JSON-файлу"
    )
    args = parser.parse_args(argv)

    try:
        result = translate(sys.stdin.read())
        with args.output.open("w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=2,
                      allow_nan=False)
            file.write("\n")
    except (TranslationError, OSError, UnicodeError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"JSON сохранён: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
