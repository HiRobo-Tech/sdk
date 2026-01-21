import asyncio
import logging
import sys

# Add the current directory to path so we can import hirobo if not installed
sys.path.append('.')

from hirobo import Robot, Subsystem, Command, Motor
# Import the native module directly for FastPID since we didn't wrap it in Python yet
# In a real package, this would be exposed via hirobo.control or similar
try:
    from hirobo._hirobo_native import FastPID
except ImportError:
    print("Warning: _hirobo_native extension not found. Build with CMake first.")
    # Mock for linting/testing without build
    class FastPID:
        def __init__(self, p, i, d): pass
        def calculate(self, t, c, dt): return 0.0
        def reset(self): pass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TestRobot")

class Drivetrain(Subsystem):
    def __init__(self):
        super().__init__()
        self.motor = Motor()
        self.pid = FastPID(1.0, 0.0, 0.1) # kP, kI, kD
        self.target_position = 0.0
        
    def periodic(self):
        # In a real robot, we wouldn't simulate physics here, 
        # but for this example we update the motor simulation
        self.motor.update(0.02) # 20ms dt
        
        # Log status occasionally
        pos = self.motor.get_position()
        vel = self.motor.get_velocity()
        # logger.info(f"Dt: Pos={pos:.2f}, Vel={vel:.2f}")

    def move_to(self, position: float):
        self.target_position = position
        
    def stop(self):
        self.motor.set(0.0)

class MoveCommand(Command):
    def __init__(self, drivetrain: Drivetrain, target: float):
        super().__init__()
        self.drivetrain = drivetrain
        self.target = target
        self.add_requirements(drivetrain)
        
    def initialize(self):
        logger.info(f"MoveCommand initialized. Target: {self.target}")
        self.drivetrain.pid.reset()
        
    def execute(self):
        current_pos = self.drivetrain.motor.get_position()
        # Calculate PID output
        output = self.drivetrain.pid.calculate(self.target, current_pos, 0.02)
        self.drivetrain.motor.set(output)
        
        if abs(self.target - current_pos) < 0.1:
            logger.info("Target reached!")
            
    def is_finished(self):
        return abs(self.target - self.drivetrain.motor.get_position()) < 0.05
        
    def end(self, interrupted):
        logger.info(f"MoveCommand ended. Interrupted: {interrupted}")
        self.drivetrain.stop()

class MyRobot(Robot):
    def robot_init(self):
        logger.info("Robot initializing...")
        self.drivetrain = Drivetrain()
        
        # Schedule a command to run immediately
        # In a real robot, this might be triggered by a button or auto mode
        cmd = MoveCommand(self.drivetrain, 10.0)
        self.scheduler.schedule(cmd)
        
        # Schedule another move after the first one (demonstrating async nature logic could go here)
        # For now, we just rely on the scheduler loop

if __name__ == "__main__":
    robot = MyRobot()
    try:
        robot.start()
    except KeyboardInterrupt:
        pass
