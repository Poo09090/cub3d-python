import sys

USAGE = "Использование: python main.py <файл.cub>"


def main() -> None:
    if len(sys.argv) != 2:
        print(USAGE, file=sys.stderr)
        sys.exit(2)

    print("сцена пока не читается", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
