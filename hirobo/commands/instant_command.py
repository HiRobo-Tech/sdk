from typing import Callable, Set
from .command import Command
from .subsystem import Subsystem

class InstantCommand(Command):
    """
    A command that runs a function once and finishes immediately.
    """
    def __init__(self, to_run: Callable[[], None], *requirements: Subsystem):
        super().__init__()
        self.to_run = to_run
        self.add_requirements(*requirements)

    def initialize(self):
        self.to_run()

    def is_finished(self):
        return True
