import foundry


def test_package_importable() -> None:
    assert foundry.__version__
