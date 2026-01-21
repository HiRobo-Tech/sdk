#include "pid_controller.h"
#include <algorithm>

namespace hirobo {

FastPID::FastPID(double kP, double kI, double kD)
    : kP_(kP), kI_(kI), kD_(kD), integral_(0.0), previous_error_(0.0) {}

double FastPID::calculate(double target, double current, double dt) {
    if (dt <= 0.0) return 0.0;

    double error = target - current;
    
    // Integral term with simple anti-windup (clamping could be added here)
    integral_ += error * dt;
    
    // Derivative term
    double derivative = (error - previous_error_) / dt;
    previous_error_ = error;
    
    return (kP_ * error) + (kI_ * integral_) + (kD_ * derivative);
}

void FastPID::reset() {
    integral_ = 0.0;
    previous_error_ = 0.0;
}

void FastPID::setGains(double kP, double kI, double kD) {
    kP_ = kP;
    kI_ = kI;
    kD_ = kD;
}

} // namespace hirobo
