import pytest

from benchmarks.workloads import make_workload


@pytest.mark.parametrize("shape,depth", [("flat", 1), ("deep", 25), ("balanced", 3)])
def test_workload_shape_and_size(tmp_path, shape, depth):
    make_workload(tmp_path, 30, shape, 1024)
    files = list(tmp_path.rglob("*.dat"))
    assert len(files) == 30
    assert max(len(path.relative_to(tmp_path).parts) for path in files) == depth
    assert all(path.stat().st_size == 1024 for path in files)
