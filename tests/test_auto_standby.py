"""Main zone auto-standby (STBY), ported from the pre-1.3 pr/new-controls branch."""
import pytest
from avr.models import AvrState, Discovery
from avr.protocol import commands
from avr.protocol.profile import load_profile
from avr.protocol.telnet_parser import TelnetParser


@pytest.mark.parametrize("token", ["15M", "30M", "60M", "OFF"])
def test_auto_standby_is_decoded_from_the_pushed_line(token):
    state = AvrState()
    parser = TelnetParser(load_profile(), Discovery())
    assert parser.feed(f"STBY{token}", state)
    assert state.values["auto_standby"] == token


def test_zone_auto_standby_is_not_mistaken_for_the_main_zone():
    state = AvrState()
    parser = TelnetParser(load_profile(), Discovery())
    parser.feed("STBY30M", state)
    parser.feed("Z2STBY60M", state)
    assert state.values["auto_standby"] == "30M"


def test_auto_standby_is_queried_on_resync_without_any_feature_gate():
    profile = load_profile()
    assert "STBY?" in commands.resync_queries(profile, Discovery())
    assert profile.controls["auto_standby"].scope == "core"
