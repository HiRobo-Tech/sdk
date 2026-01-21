#include <pybind11/pybind11.h>
#include "pid_controller.h"
#include "motor_wrapper.h"

namespace py = pybind11;
using namespace hirobo;

PYBIND11_MODULE(_hirobo_native, m) {
    m.doc() = "HiROBO Native C++ Core Module";

    py::class_<FastPID>(m, "FastPID")
        .def(py::init<double, double, double>(), py::arg("kP"), py::arg("kI"), py::arg("kD"))
        .def("calculate", &FastPID::calculate, 
             py::arg("target"), py::arg("current"), py::arg("dt"),
             py::call_guard<py::gil_scoped_release>(),
             "Calculate PID output. Releases GIL.")
        .def("reset", &FastPID::reset, "Reset PID state")
        .def("set_gains", &FastPID::setGains, py::arg("kP"), py::arg("kI"), py::arg("kD"))
        .def_property_readonly("kP", &FastPID::getP)
        .def_property_readonly("kI", &FastPID::getI)
        .def_property_readonly("kD", &FastPID::getD);

    py::class_<NativeMotor>(m, "NativeMotor")
        .def(py::init<>())
        .def("set_power", &NativeMotor::setPower, py::arg("power"))
        .def("get_position", &NativeMotor::getPosition)
        .def("get_velocity", &NativeMotor::getVelocity)
        .def("update", &NativeMotor::update, 
             py::arg("dt"),
             py::call_guard<py::gil_scoped_release>(),
             "Update motor simulation. Releases GIL.")
        .def("reset", &NativeMotor::reset);
}
