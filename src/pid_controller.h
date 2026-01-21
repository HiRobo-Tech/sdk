#pragma once

namespace hirobo {

class FastPID {
public:
    FastPID(double kP, double kI, double kD);
    
    double calculate(double target, double current, double dt);
    void reset();
    
    // Getters and setters
    void setGains(double kP, double kI, double kD);
    double getP() const { return kP_; }
    double getI() const { return kI_; }
    double getD() const { return kD_; }

private:
    double kP_;
    double kI_;
    double kD_;
    
    double integral_;
    double previous_error_;
};

} // namespace hirobo
