cmake_minimum_required(VERSION 3.15)
project(hirobo_sdk)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find Python
find_package(Python3 COMPONENTS Interpreter Development REQUIRED)

# Fetch pybind11 automatically
include(FetchContent)
FetchContent_Declare(
  pybind11
  GIT_REPOSITORY https://github.com/pybind/pybind11.git
  GIT_TAG        v2.11.1
)
FetchContent_MakeAvailable(pybind11)

# Create the extension module
pybind11_add_module(_hirobo_native
    src/bindings.cpp
    src/pid_controller.cpp
    src/motor_wrapper.cpp
)

# Set output directory to the python package folder
set_target_properties(_hirobo_native PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_SOURCE_DIR}/hirobo"
)

if(WIN32)
    set_target_properties(_hirobo_native PROPERTIES
        SUFFIX ".pyd"
    )
endif()
