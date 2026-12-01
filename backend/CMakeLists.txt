cmake_minimum_required(VERSION 3.25)
project(backend-studify LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Crow REQUIRED)
find_package(Torch REQUIRED)

set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${TORCH_CXX_FLAGS}")

add_executable(${PROJECT_NAME} src/main.cpp)

# Explicitly add the Torch include directories
target_include_directories(${PROJECT_NAME} PRIVATE 
    ${TORCH_INCLUDE_DIRS}
)

target_link_libraries(${PROJECT_NAME} PRIVATE 
    Crow::Crow 
    ${TORCH_LIBRARIES}
)