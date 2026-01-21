#include "motor_wrapper.h"
#include <algorithm>
#include <cmath>

namespace hirobo {

NativeMotor::NativeMotor() 
    : power_(0.0), position_(0.0), velocity_(0.0) {}

void NativeMotor::setPower(double power) {
    // Clamp power between -1.0 and 1.0
    power_ = std::max(-1.0, std::min(1.0, power));
}

double NativeMotor::getPosition() const {
    return position_;
}

double NativeMotor::getVelocity() const {
    return velocity_;
}

void NativeMotor::update(double dt) {
    if (dt <= 0.0) return;

    // Simple physics simulation
    // Target velocity based on power
    double target_velocity = power_ * MAX_SPEED;
    
    // Accelerate towards target velocity
    double delta_v = target_velocity - velocity_;
    double max_delta = ACCELERATION * dt;
    
    if (std::abs(delta_v) > max_delta) {
        velocity_ += std::copysign(max_delta, delta_v);
    } else {
        velocity_ = target_velocity;
    }
    
    // Update position
    position_ += velocity_ * dt;
}

void NativeMotor::reset() {
    power_ = 0.0;
    position_ = 0.0;
    velocity_ = 0.0;
}

} // namespace hirobo
