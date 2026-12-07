"""Changing the power mode through tuned's nitro-* profiles."""

import configparser
from pathlib import Path

import pytest

import nitro_panel as np

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def fake_tuned(fake_sys, monkeypatch):
    """Install the nitro-* profiles in the fake tuned folder and record switches.

    A switch writes the profile's mode, as tuned does.
    """
    modes = {}
    for profile in (ROOT / "data" / "tuned").iterdir():
        (fake_sys.tuned / profile.name).mkdir()
        conf = (profile / "tuned.conf").read_text()
        (fake_sys.tuned / profile.name / "tuned.conf").write_text(conf)
        parser = configparser.ConfigParser()
        parser.read_string(conf)
        modes[profile.name] = parser["acpi"]["platform_profile"]

    switches = []

    def switch(name):
        switches.append(name)
        fake_sys.profile.write_text(modes[name] + "\n")
        (fake_sys.tuned / "active_profile").write_text(name + "\n")
        return True

    monkeypatch.setattr(np, "tuned_switch", switch)
    return switches


def test_every_mode_has_a_shipped_profile_that_sets_it():
    for mode, label in np.POWER_MODES:
        conf = ROOT / "data" / "tuned" / f"nitro-{label.lower()}" / "tuned.conf"
        parser = configparser.ConfigParser()
        parser.read_string(conf.read_text())
        assert parser["acpi"]["platform_profile"] == mode
        assert "include" not in parser["main"], "the stock profiles fail verify on laptops"
        # Only Turbo may pin the CPU to its highest clocks
        assert parser["cpu"]["governor"] == "powersave"
        assert (parser["cpu"]["energy_performance_preference"] == "performance") == (label == "Turbo")
        # Only Eco turns boost off; Quiet's limit comes from the firmware
        assert (parser["cpu"]["boost"] == "0") == (label == "Eco")


def test_no_profiles_means_no_tuned(fake_sys):
    assert np.tuned_profile("balanced") is None
    np.write_power_mode("quiet")
    assert fake_sys.read(fake_sys.profile) == "quiet"


def test_mode_changes_go_through_tuned(fake_sys, fake_tuned):
    np.set_power_mode("turbo")
    assert fake_tuned == ["nitro-turbo"]
    assert fake_sys.read(fake_sys.profile) == "performance"

    assert np.apply_profile({"power": "quiet"}) == []
    assert fake_tuned == ["nitro-turbo", "nitro-quiet"]


def test_falls_back_to_sysfs_when_tuned_does_not_answer(fake_sys, fake_tuned, monkeypatch):
    monkeypatch.setattr(np, "tuned_switch", lambda name: False)
    np.write_power_mode("balanced-performance")
    assert fake_sys.read(fake_sys.profile) == "balanced-performance"


def test_sync_follows_a_mode_the_driver_changed(fake_sys, fake_tuned):
    (fake_sys.tuned / "active_profile").write_text("nitro-balanced\n")
    assert np.sync_tuned() is None  # already in step
    fake_sys.profile.write_text("balanced-performance\n")  # the NitroSense key
    assert np.sync_tuned() == "nitro-performance"
    assert fake_tuned == ["nitro-performance"]


def test_wait_for_mode(fake_sys):
    assert np.wait_for_mode("balanced")
    # tuned's passing mode never turns into the wanted one: give up, don't hang
    assert not np.wait_for_mode("performance", timeout=0.1)


def test_charger_event_without_a_profile_syncs_tuned(fake_sys, fake_tuned):
    (fake_sys.tuned / "active_profile").write_text("nitro-performance\n")
    daemon = np.Daemon.__new__(np.Daemon)  # skip __init__, which connects to D-Bus
    daemon.pending_apply = None
    daemon.pending_sync = None
    daemon.on_battery = True
    daemon.apply_for_power_source()
    assert fake_tuned == ["nitro-balanced"]
