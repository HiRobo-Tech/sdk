try:
    from .._hirobo_native import NativeMotor as _NativeMotor
except ImportError:
    # Fallback for when the C++ extension isn't built yet (e.g. during linting)
    class _NativeMotor:
        def set_power(self, power: float): pass
        def get_position(self) -> float: return 0.0
        def get_velocity(self) -> float: return 0.0
        def update(self, dt: float): pass
        def reset(self): pass

class Motor:
    """
    Python wrapper around the C++ NativeMotor class.
    """
    def __init__(self):
        self._native = _NativeMotor()

    def set(self, power: float) -> None:
        """Set motor power (-1.0 to 1.0)."""
        self._native.set_power(power)

    def get_position(self) -> float:
        """Get current motor position."""
        return self._native.get_position()

    def get_velocity(self) -> float:
        """Get current motor velocity."""
        return self._native.get_velocity()

    def update(self, dt: float) -> None:
        """Update simulation state (only for simulation)."""
        self._native.update(dt)

    def reset(self) -> None:
        """Reset motor state."""
        self._native.reset()
