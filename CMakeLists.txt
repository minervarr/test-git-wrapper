# test-git-wrapper: tests of git_wrapper (C++ unit tests + the Python builder tests).
# The program lives in a SIBLING repository (src-git-wrapper); the documentation in doc-git-wrapper.
# Nothing is nested; override the paths with the cache variables below.
#
#   cmake -S test-git-wrapper -B build -G Ninja && cmake --build build && ctest --test-dir build
cmake_minimum_required(VERSION 3.22.1)
project(git_wrapper_tests_root CXX C)

set(GW_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src-git-wrapper" CACHE PATH
    "Path of the git_wrapper program repository (src-git-wrapper)")
set(GW_DOC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../doc-git-wrapper" CACHE PATH
    "Path of the git_wrapper documentation repository (doc-git-wrapper)")
get_filename_component(GW_SRC_DIR "${GW_SRC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
get_filename_component(GW_DOC_DIR "${GW_DOC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
if(NOT EXISTS "${GW_SRC_DIR}/CMakeLists.txt" OR NOT EXISTS "${GW_SRC_DIR}/src/main.cc")
  message(FATAL_ERROR
    "test-git-wrapper: the program (src-git-wrapper) was not found at '${GW_SRC_DIR}'.\n"
    "Clone/place src-git-wrapper next to test-git-wrapper, or pass -DGW_SRC_DIR=/path/to/src-git-wrapper.")
endif()
if(NOT EXISTS "${GW_DOC_DIR}/docs")
  message(STATUS "test-git-wrapper: doc-git-wrapper not found at '${GW_DOC_DIR}' (no test needs it; "
                 "pass -DGW_DOC_DIR=/path/to/doc-git-wrapper if you want it recorded).")
endif()

# The program itself (target git_wrapper), built as a subproject.
add_subdirectory("${GW_SRC_DIR}" "${CMAKE_CURRENT_BINARY_DIR}/gw_src")

# Unit tests for the pure credential-resolution logic (URL parsing, rule
# matching, shell quoting). No toolchain or network needed; run with `ctest`.
enable_testing()
if(WIN32)
    set(GW_PLATFORM_SOURCE ${GW_SRC_DIR}/src/platform/windows/process_win.cc)
else()
    set(GW_PLATFORM_SOURCE ${GW_SRC_DIR}/src/platform/linux/process_posix.cc)
endif()
add_executable(git_wrapper_tests
    tests/forge_test.cc
    ${GW_SRC_DIR}/src/util.cc
    ${GW_SRC_DIR}/src/forge.cc
    ${GW_SRC_DIR}/src/credstore.cc
    ${GW_PLATFORM_SOURCE}
)
target_include_directories(git_wrapper_tests PRIVATE ${GW_SRC_DIR}/src)
target_compile_features(git_wrapper_tests PRIVATE cxx_std_17)
if(MSVC)
    target_compile_options(git_wrapper_tests PRIVATE /utf-8)
endif()
add_test(NAME git_wrapper_tests COMMAND git_wrapper_tests)

# The tests of the Python build tooling (src-git-wrapper/scripts): 112 pytest tests, no toolchain needed.
# In the original repository they were run by hand (`cd scripts && uv run pytest`), not by ctest; here they
# are registered as ONE extra ctest test. It is skipped (exit 77) when pytest is not importable by
# Python3_EXECUTABLE (pass -DPython3_EXECUTABLE=<python with pytest>, e.g. a `uv sync` venv).
find_package(Python3 3.12 COMPONENTS Interpreter)
if(Python3_Interpreter_FOUND)
    add_test(NAME git_wrapper_builder_pytest
             COMMAND ${Python3_EXECUTABLE} -m pytest -q ${CMAKE_CURRENT_SOURCE_DIR}/builder_tests
                     -p no:cacheprovider)
    set_tests_properties(git_wrapper_builder_pytest PROPERTIES
        ENVIRONMENT "GW_SRC_DIR=${GW_SRC_DIR}"
        SKIP_REGULAR_EXPRESSION "No module named pytest")
endif()
