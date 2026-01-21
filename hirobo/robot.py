from .commands.scheduler import Scheduler

class Robot:
    """
    Main robot container class.
    Users should inherit from this class and implement the _init methods.
    """
    
    def __init__(self):
        self.scheduler = Scheduler.get_instance()

    def robot_init(self) -> None:
        """Called once when the robot starts."""
        pass

    def robot_periodic(self) -> None:
        """Called every loop cycle."""
        pass

    def autonomous_init(self) -> None:
        """Called when autonomous mode starts."""
        pass

    def autonomous_periodic(self) -> None:
        """Called periodically during autonomous."""
        pass

    def teleop_init(self) -> None:
        """Called when teleop mode starts."""
        pass

    def teleop_periodic(self) -> None:
        """Called periodically during teleop."""
        pass

    def start(self) -> None:
        """Start the robot main loop."""
        self.robot_init()
        self.scheduler.run()
