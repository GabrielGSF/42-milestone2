from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex4 import (
    AggressiveStrategy,
    BattleStrategy,
    InvalidStrategyError,
    NormalStrategy,
)


def battle(opponents: list[tuple[CreatureFactory, BattleStrategy]]) -> None:

    fighters = [
        (factory.create_base(), strategy) for factory, strategy in opponents
    ]
    print("*** Tournament ***")
    print(f"{len(fighters)} opponents involved")
    try:
        for i in range(len(fighters)):
            for j in range(i + 1, len(fighters)):
                creature_a, strategy_a = fighters[i]
                creature_b, strategy_b = fighters[j]
                print("\n* Battle *")
                print(creature_a.describe())
                print(" vs.")
                print(creature_b.describe())
                print(" now fight!")
                strategy_a.act(creature_a)
                strategy_b.act(creature_b)
    except InvalidStrategyError as error:
        print(f"Battle error, aborting tournament: {error}")


def show_opponents(
    opponents: list[tuple[CreatureFactory, BattleStrategy]]
) -> None:

    labels = [
        f"({factory.create_base().name}+{strategy.name})"
        for factory, strategy in opponents
    ]
    print(" [ " + ", ".join(labels) + " ]")


def main() -> None:
    flame = FlameFactory()
    transform = TransformCreatureFactory()
    normal = NormalStrategy()
    aggressive = AggressiveStrategy()

    print("Tournament 0 (basic)")
    basic: list[tuple[CreatureFactory, BattleStrategy]] = [
        (flame, normal),
        (transform, aggressive),
    ]
    show_opponents(basic)
    battle(basic)

    print("\nTournament 1 (error)")
    error: list[tuple[CreatureFactory, BattleStrategy]] = [
        (transform, aggressive),
        (flame, aggressive),
    ]
    show_opponents(error)
    battle(error)


if __name__ == "__main__":
    main()
