# The PS2Recomp parts the port uses (runtime/README.md). Replaces upstream's top-level CMakeLists.txt, which also
# builds the analyzer, the studio, the unit tests and the Android/Vita targets.

if(CMAKE_SYSTEM_PROCESSOR MATCHES "^(arm64|aarch64|ARM64)$")
    include(FetchContent)
    FetchContent_Declare(
        sse2neon
        URL "https://github.com/DLTcollab/sse2neon/archive/refs/tags/v1.8.0.tar.gz"
        DOWNLOAD_EXTRACT_TIMESTAMP TRUE
    )
    FetchContent_GetProperties(sse2neon)
    if(NOT sse2neon_POPULATED)
        FetchContent_Populate(sse2neon)
    endif()
    add_compile_definitions(USE_SSE2NEON=1)
    include_directories("${sse2neon_SOURCE_DIR}")
endif()

if(URBAN_BUILD_RECOMP)
    add_subdirectory(ps2xRecomp)
endif()

add_subdirectory(ps2xIOP)
add_subdirectory(ps2xRuntime)

if(URBAN_BUILD_TOOLS)
    add_subdirectory(ps2xTest)
endif()
