from abc import ABC, abstractmethod
from typing import Any

class DataProcessor(ABC):

    @abstractmethod
    def validate(self, data: Any) -> bool:

    @abstractmethod
    def ingest(self, data: Any) -> None:
    
    def output(self) -> tuple[int, str]:

class NumericProcessor(DataProcessor):
    
    def validate(self, )

class TextProcessor(DataProcessor):
    ...

class LogProcessor(DataProcessor):
    ...

