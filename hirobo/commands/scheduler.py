import asyncio
import logging
from typing import Set, Dict, List, Optional
from .command import Command
from .subsystem import Subsystem

logger = logging.getLogger(__name__)

class Scheduler:
    """
    Singleton scheduler that manages command execution and the main loop.
    """
    _instance: Optional['Scheduler'] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Scheduler, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        self._subsystems: Set[Subsystem] = set()
        self._scheduled_commands: Set[Command] = set()
        self._requirements: Dict[Subsystem, Command] = {}
        self._buttons: List['Button'] = [] 
        self._initialized = True
        self._running = False

    @classmethod
    def get_instance(cls) -> 'Scheduler':
        if cls._instance is None:
            cls._instance = Scheduler()
        return cls._instance

    def register_subsystem(self, subsystem: Subsystem) -> None:
        """Register a subsystem to be updated periodically."""
        self._subsystems.add(subsystem)

    def register_button(self, button: 'Button') -> None:
        """Register a button to be polled."""
        self._buttons.append(button)

    def cancel(self, command: Command) -> None:
        """Cancel a running command."""
        if command in self._scheduled_commands:
            command.end(interrupted=True)
            self._scheduled_commands.discard(command)
            # Cleanup requirements
            for req in command.get_requirements():
                if req in self._requirements and self._requirements[req] == command:
                    del self._requirements[req]
                    req.set_current_command(None)

    def schedule(self, command: Command) -> None:
        """Schedule a command for execution."""
        # Check requirements
        requirements = command.get_requirements()
        
        # Intercept conflicting commands
        for req in requirements:
            if req in self._requirements:
                current_cmd = self._requirements[req]
                if current_cmd != command:
                    current_cmd.end(interrupted=True)
                    self._scheduled_commands.discard(current_cmd)
                    # Clean up requirements for the interrupted command
                    for r in current_cmd.get_requirements():
                        if r in self._requirements:
                            del self._requirements[r]
            
            # Lock the subsystem
            self._requirements[req] = command
            req.set_current_command(command)

        # command.initialize()  <-- REMOVED: Deferred to loop
        self._scheduled_commands.add(command)

    def run(self) -> None:
        """Run the scheduler loop."""
        # This calls the async run method
        asyncio.run(self.run_async())

    async def run_async(self) -> None:
        """Main async loop."""
        self._running = True
        logger.info("Scheduler started.")
        
        # Track initialized commands to know when to call initialize()
        self._initialized_commands: Set[Command] = set()
        
        try:
            while self._running:
                self._run_loop_iteration()
                # Run at 50Hz (20ms period)
                await asyncio.sleep(0.02)
        except KeyboardInterrupt:
            logger.info("Scheduler interrupted.")
        finally:
            self._running = False

    def _run_loop_iteration(self) -> None:
        """Single iteration of the scheduler logic."""
        
        # 0. Poll buttons
        for button in self._buttons:
            button.poll()
        
        # 1. Run subsystem periodic methods
        for subsystem in self._subsystems:
            subsystem.periodic()
            
            # Schedule default commands if idle
            if subsystem not in self._requirements:
                default_cmd = subsystem.get_default_command()
                if default_cmd and default_cmd not in self._scheduled_commands:
                    self.schedule(default_cmd)

        # 2. Run scheduled commands
        finished_commands = []
        
        for command in list(self._scheduled_commands): # Copy set to allow modification
            # Initialize if not yet initialized
            if command not in self._initialized_commands:
                command.initialize()
                self._initialized_commands.add(command)

            command.execute()
            
            if command.is_finished():
                command.end(interrupted=False)
                finished_commands.append(command)

        # 3. Cleanup finished commands
        for command in finished_commands:
            self._scheduled_commands.discard(command)
            self._initialized_commands.discard(command)
            for req in command.get_requirements():
                if req in self._requirements and self._requirements[req] == command:
                    del self._requirements[req]
                    req.set_current_command(None)
