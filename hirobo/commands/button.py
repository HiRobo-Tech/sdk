from typing import Callable, Optional, Union
from .scheduler import Scheduler
from .command import Command
from .instant_command import InstantCommand

class Button:
    """
    A button that can trigger commands.
    """
    def __init__(self, get_state: Callable[[], bool]):
        self.get_state = get_state
        self.scheduler = Scheduler.get_instance()
        self.scheduler.register_button(self)
        
        self._when_pressed_cmd: Optional[Command] = None
        self._when_released_cmd: Optional[Command] = None
        self._while_held_cmd: Optional[Command] = None
        
        self._last_state = False

    def _wrap_command(self, cmd_or_func: Union[Command, Callable]) -> Command:
        if isinstance(cmd_or_func, Command):
            return cmd_or_func
        elif callable(cmd_or_func):
            return InstantCommand(cmd_or_func)
        else:
            raise ValueError("Argument must be a Command or callable")

    def when_pressed(self, cmd_or_func: Union[Command, Callable]) -> Union['Button', Callable]:
        """
        Schedule command when button is pressed (rising edge).
        Can be used as a decorator: @btn.when_pressed
        """
        # Support decorator usage
        if callable(cmd_or_func) and not isinstance(cmd_or_func, Command):
            # It's a function, wrap it
            cmd = InstantCommand(cmd_or_func)
            self._when_pressed_cmd = cmd
            return cmd_or_func # Return original function to keep decorator transparent
        
        self._when_pressed_cmd = self._wrap_command(cmd_or_func)
        return self

    def when_released(self, cmd_or_func: Union[Command, Callable]) -> Union['Button', Callable]:
        """Schedule command when button is released (falling edge)."""
        if callable(cmd_or_func) and not isinstance(cmd_or_func, Command):
            cmd = InstantCommand(cmd_or_func)
            self._when_released_cmd = cmd
            return cmd_or_func
            
        self._when_released_cmd = self._wrap_command(cmd_or_func)
        return self

    def while_held(self, cmd_or_func: Union[Command, Callable]) -> Union['Button', Callable]:
        """Schedule command when pressed, cancel when released."""
        if callable(cmd_or_func) and not isinstance(cmd_or_func, Command):
            # For while_held, InstantCommand doesn't make much sense usually (it finishes instantly),
            # but we allow it for consistency.
            cmd = InstantCommand(cmd_or_func)
            self._while_held_cmd = cmd
            return cmd_or_func

        self._while_held_cmd = self._wrap_command(cmd_or_func)
        return self

    def poll(self) -> None:
        """Called by scheduler to check button state."""
        current_state = self.get_state()
        
        # Rising edge
        if current_state and not self._last_state:
            if self._when_pressed_cmd:
                self.scheduler.schedule(self._when_pressed_cmd)
            if self._while_held_cmd:
                self.scheduler.schedule(self._while_held_cmd)
        
        # Falling edge
        if not current_state and self._last_state:
            if self._when_released_cmd:
                self.scheduler.schedule(self._when_released_cmd)
            if self._while_held_cmd:
                self._while_held_cmd.end(interrupted=True)
                # We need to manually cancel it from scheduler if it's running
                # (The scheduler doesn't have a direct 'cancel' method exposed yet, 
                #  but end() is called. We rely on the command's is_finished or 
                #  scheduler logic. For 'while_held', we usually want to force stop.)
                # In a full implementation, Scheduler would have a cancel(cmd) method.
                # For now, we'll implement a simple cancel in Scheduler.
                self.scheduler.cancel(self._while_held_cmd)

        self._last_state = current_state
