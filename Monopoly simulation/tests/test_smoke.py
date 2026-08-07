import numpy
import matplotlib


def test_dependencies_import():
    assert numpy.__version__
    assert matplotlib.__version__
