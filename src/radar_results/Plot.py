from abc import ABC, abstractmethod

class Plot(ABC):

    @abstractmethod
    def get_title(self) -> str:
        pass

    @abstractmethod
    def get_xvalues(self) -> list:
        pass

    @abstractmethod
    def get_yvalues(self) -> list:
        pass

    @abstractmethod
    def get_state(self) -> dict:
        pass