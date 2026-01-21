from abc import ABC, abstractmethod
from typing import Set, TYPE_CHECKING

if TYPE_CHECKING:
    from .subsystem import Subsystem

class Command(ABC):
    """
    Abstract base class for all commands.
    Commands are state machines that have a lifecycle:
    initialize -> execute (loop) -> end
    """
    
    def __init__(self):
        self._requirements: Set['Subsystem'] = set()

    def add_requirements(self, *subsystems: 'Subsystem') -> None:
        """Add required subsystems that this command needs exclusive access to."""
        self._requirements.update(subsystems)

    def get_requirements(self) -> Set['Subsystem']:
        """Get the set of subsystems required by this command."""
        return self._requirements

    def initialize(self) -> None:
        """Called once when the command is scheduled."""
        pass

    def execute(self) -> None:
        """Called repeatedly while the command is running."""
        pass

    def is_finished(self) -> bool:
        """
        Returns True when the command should end.
        Default implementation returns False (runs forever until interrupted).
        """
        return False

    def end(self, interrupted: bool) -> None:
        """
        Called when the command ends.
        :param interrupted: True if the command was interrupted by another command.
        """
        pass
