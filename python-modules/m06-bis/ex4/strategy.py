from abc import ABC, abstractmethod

from ex3 import Creature, TransformCapability


class InvalidStrategyError(Exception):
    pass


class BattleStrategy(ABC):

    name: str = "Battle"

    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        pass

    @abstractmethod
    def act(self, creature: Creature) -> None:
        pass

    def _invalid(self, creature: Creature) -> InvalidStrategyError:
        return InvalidStrategyError(
            f"Invalid Creature '{creature.name}' "
            f"for this {self.name.lower()} strategy"
        )


class NormalStrategy(BattleStrategy):

    name: str = "Normal"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, Creature)

    def act(self, creature: Creature) -> None:
        if not self.is_valid(creature):
            raise self._invalid(creature)
        print(creature.attack())


class AggressiveStrategy(BattleStrategy):

    name: str = "Aggressive"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)

    def act(self, creature: Creature) -> None:
        if not isinstance(creature, TransformCapability):
            raise self._invalid(creature)
        print(creature.transform())
        print(creature.attack())
        print(creature.revert())
