import sys

from src.exporter import run_export
from src.importer import run_import
from src.names import GROUP_NAMES

USAGE = "Aufruf: hundeschule.exe /n | /imp | /exp"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(USAGE)
        return 1

    flag = argv[1]
    if flag == "/n":
        print(GROUP_NAMES)
        return 0
    if flag == "/imp":
        return run_import()
    if flag == "/exp":
        return run_export()

    print(USAGE)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
