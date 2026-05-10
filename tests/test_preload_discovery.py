# tests/test_preload_discovery.py

from scripts.preload_icons import discover_icons


def test_discover_icons():
    icons = discover_icons()
    assert isinstance(icons, list)
    assert all("icon_type" in i for i in icons)
