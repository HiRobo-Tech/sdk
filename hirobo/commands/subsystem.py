from abc import ABC
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .command import Command

class Subsystem(ABC):
    """
    Base class for robot subsystems.
    Subsystems represent hardware mechanisms (drivetrain, arm, etc).
    """
    
    def __init__(self):
        self._default_command: Optional['Command'] = None
        self._current_command: Optional['Command'] = None

    def periodic(self) -> None:
        """
        Called periodically by the scheduler.
        Useful for updating sensor readings or safety checks.
        """
        pass

    def set_default_command(self, command: 'Command') -> None:
        """
        Set the default command to run when no other command is using this subsystem.
        """
        self._default_command = command
        # Auto-require this subsystem
        command.add_requirements(self)

    def get_default_command(self) -> Optional['Command']:
        return self._default_command

    def get_current_command(self) -> Optional['Command']:
        return self._current_command

    def set_current_command(self, command: Optional['Command']) -> None:
        self._current_command = command
