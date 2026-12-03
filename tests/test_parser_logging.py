"""Lines the parser does not recognise are logged at debug level for diagnosis."""
import logging

from avr.models import AvrState, Discovery
from avr.protocol.profile import load_profile
from avr.protocol.telnet_parser import TelnetParser


def _parser() -> TelnetParser:
    return TelnetParser(load_profile(), Discovery())


def test_unrecognised_line_is_logged(caplog):
    parser = _parser()
    with caplog.at_level(logging.DEBUG):
        assert parser.feed("QQUNKNOWN 123", AvrState()) is False
    assert "QQUNKNOWN 123" in caplog.text


def test_understood_lines_are_not_logged(caplog):
    parser = _parser()
    state = AvrState()
    assert parser.understands("PSDYNVOL LIT")
    with caplog.at_level(logging.DEBUG):
        assert parser.feed("PSDYNVOL LIT", state) is True
        assert parser.feed("PSDYNVOL LIT", state) is True  # repeat push
    assert "not recognised" not in caplog.text
