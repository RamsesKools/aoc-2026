ROOM_SIZE = 19
EXPANSIONS = 8


def main() -> None:
    distance = 1224
    exact = [1224, 37012, 1130744]

    growth = 427516
    distance = 1130744

    for _ in range(3, EXPANSIONS + 1):
        growth = 3 * growth - 8
        distance = ROOM_SIZE * distance + growth

    print(distance)


if __name__ == '__main__':
    main()
