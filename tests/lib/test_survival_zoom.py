import pytest

from lib.survival_zoom import check_zoom, check_plates

HD = (1920, 1080)


def test_original_permitted_at_boundary():
    assert "WARN" in check_zoom("wide", [1, 1.15], (1672, 941), HD)
    assert "OK" in check_zoom("wide", [1, 1.15], (2208, 1242), HD)


@pytest.mark.parametrize("size", [(2879, 1620), (2880, 1619), (1920, 1080)])
def test_both_axes_and_zoom_out(size):
    with pytest.raises(ValueError, match="2880x1620"):
        check_zoom("signal", [1.5, 1], size, HD)


def test_exact_medium_limits():
    assert "OK" in check_zoom("signal", [1, 1.5], (2880, 1620), HD)
    assert "OK" in check_zoom("signal", [1, 2], (3840, 2160), HD)
    with pytest.raises(ValueError, match="native pixels"):
        check_zoom("street", [1, 1.151], HD, HD)


@pytest.mark.parametrize("peak", [2.001, 2.48, 3.3])
def test_city_closeups_need_new_art(peak):
    with pytest.raises(ValueError, match="dedicated illustration"):
        check_zoom("insert", [peak, peak], (8000, 5000), HD)


def test_no_relative_plate_paths(tmp_path):
    with pytest.raises(ValueError, match="invalid plate"):
        check_plates([dict(plate="../other.png", id="shot", zoom=[1, 1])], tmp_path, HD)
