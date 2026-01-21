#pragma once

namespace hirobo {

class NativeMotor {
public:
    NativeMotor();
    
    void setPower(double power);
    double getPosition() const;
    double getVelocity() const;
    
    // Simulation update
    void update(double dt);
    
    // Reset simulation state
    void reset();

private:
    double power_;
    double position_;
    double velocity_;
    
    // Simulation constants
    static constexpr double MAX_SPEED = 100.0; // units/sec
    static constexpr double ACCELERATION = 50.0; // units/sec^2
};

} // namespace hirobo
