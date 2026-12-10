native_build_dir := "build/native"

native-build:
    cmake -S . -B {{ native_build_dir }} -G Ninja \
        -DBUILD_STANDALONE=ON \
        -DBUILD_BINGO=OFF \
        -DBUILD_BINGO_ELASTIC=OFF \
        -DBUILD_INDIGO=ON \
        -DBUILD_INDIGO_UTILS=OFF \
        -DBUILD_INDIGO_WRAPPERS=ON \
        -DBUILD_INDIGO_WRAPPERS_PYTHON=ON \
        -DBUILD_INDIGO_WRAPPERS_JAVA=OFF \
        -DBUILD_INDIGO_WRAPPERS_DOTNET=OFF \
        -DENABLE_TESTS=ON \
        -DCMAKE_BUILD_TYPE=Release
    cmake --build {{ native_build_dir }} --target indigo indigo-renderer indigo-integration-tests-prepare --parallel 2

native-crossing-bonds: native-build
    PYTHONPATH="$PWD/api/python" python api/tests/integration/test.py -p 'rendering/crossing_bonds.py'
