from ex3 import Creature, TransformCapability, TransformCreatureFactory


def test_transform(label: str, creature: Creature) -> None:
    print(f" {label}:")
    print(creature.describe())
    print(creature.attack())
    if not isinstance(creature, TransformCapability):
        print(f"{creature.name} has no transform capability")
        return
    print(creature.transform())
    print(creature.attack())
    print(creature.revert())


def main() -> None:
    print("Testing Creature with transform capability")
    factory = TransformCreatureFactory()
    test_transform("base", factory.create_base())
    test_transform("evolved", factory.create_evolved())


if __name__ == "__main__":
    main()
