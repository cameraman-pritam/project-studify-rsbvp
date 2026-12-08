cmake_minimum_required(VERSION 3.25)
project(backend-studify LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

set(THIRD_PARTY_DIR "${CMAKE_CURRENT_SOURCE_DIR}/third_party")
if(EXISTS "${THIRD_PARTY_DIR}/libtorch" AND NOT DEFINED CMAKE_PREFIX_PATH)
    list(APPEND CMAKE_PREFIX_PATH "${THIRD_PARTY_DIR}/libtorch")
endif()

find_package(Torch REQUIRED)
find_package(SQLite3 REQUIRED)
find_package(Threads REQUIRED)

if(EXISTS "${THIRD_PARTY_DIR}/json/include/nlohmann/json.hpp")
    add_library(studify_json INTERFACE)
    target_include_directories(studify_json INTERFACE "${THIRD_PARTY_DIR}/json/include")
else()
    find_package(nlohmann_json REQUIRED)
    add_library(studify_json ALIAS nlohmann_json::nlohmann_json)
endif()

if(EXISTS "${THIRD_PARTY_DIR}/Crow/include/crow.h")
    add_library(studify_crow INTERFACE)
    target_include_directories(studify_crow INTERFACE "${THIRD_PARTY_DIR}/Crow/include")
    if(EXISTS "${THIRD_PARTY_DIR}/asio/asio/include/asio.hpp")
        target_include_directories(studify_crow INTERFACE "${THIRD_PARTY_DIR}/asio/asio/include")
        target_compile_definitions(studify_crow INTERFACE ASIO_STANDALONE)
    endif()
    target_link_libraries(studify_crow INTERFACE Threads::Threads)
else()
    find_package(Crow REQUIRED)
    add_library(studify_crow ALIAS Crow::Crow)
endif()

if(EXISTS "/opt/libtorch/lib")
    set(CMAKE_BUILD_RPATH "/opt/libtorch/lib")
    set(CMAKE_INSTALL_RPATH "/opt/libtorch/lib")
elseif(EXISTS "${THIRD_PARTY_DIR}/libtorch/lib")
    set(CMAKE_BUILD_RPATH "${THIRD_PARTY_DIR}/libtorch/lib")
    set(CMAKE_INSTALL_RPATH "${THIRD_PARTY_DIR}/libtorch/lib")
endif()

# Core domain & persistence library
add_library(studify_core STATIC
    src/syllabus_loader.cpp
    src/scheduling_engine.cpp
    src/persistence_sqlite.cpp
)
target_include_directories(studify_core PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)
target_link_libraries(studify_core PUBLIC
    studify_json
    SQLite3::SQLite3
    Threads::Threads
)
target_compile_options(studify_core PRIVATE -O3 -Wall -Wextra)

# Training CLI executable
add_executable(studify-train src/train.cpp)
target_include_directories(studify-train PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${TORCH_INCLUDE_DIRS}
)
target_link_libraries(studify-train PRIVATE
    ${TORCH_LIBRARIES}
    studify_json
    Threads::Threads
)
target_compile_options(studify-train PRIVATE -O3 -Wall -Wextra)

# Crow C++ Backend HTTP Server
add_executable(${PROJECT_NAME}
    src/main.cpp
    src/api_server.cpp
)
target_include_directories(${PROJECT_NAME} PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${TORCH_INCLUDE_DIRS}
)
target_link_libraries(${PROJECT_NAME} PRIVATE
    studify_core
    studify_crow
    ${TORCH_LIBRARIES}
    Threads::Threads
)
target_compile_options(${PROJECT_NAME} PRIVATE -O3 -Wall -Wextra)

# Optional GoogleTest Suite
find_package(GTest QUIET)
if(GTest_FOUND)
    enable_testing()
    add_executable(studify-tests
        tests/test_ann_dataset.cpp
        tests/test_scheduling_engine.cpp
        tests/test_persistence.cpp
    )
    target_include_directories(studify-tests PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${TORCH_INCLUDE_DIRS}
    )
    target_link_libraries(studify-tests PRIVATE
        studify_core
        ${TORCH_LIBRARIES}
        GTest::gtest_main
    )
    add_test(NAME StudifyUnitTests COMMAND studify-tests WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/..)
endif()
