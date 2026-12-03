"""Momentary actions (button surface), ported from the pre-1.3 pr/new-controls branch."""
import conftest
from avr.protocol.profile import load_profile

SAVE_COMMANDS = {
    "quick_select_1_save": ("Quick Select1", "MSQUICK1 MEMORY"),
    "quick_select_2_save": ("Quick Select2", "MSQUICK2 MEMORY"),
    "quick_select_3_save": ("Quick Select3", "MSQUICK3 MEMORY"),
    "quick_select_4_save": ("Quick Select4", "MSQUICK4 MEMORY"),
}


def test_the_profile_lists_the_save_quick_select_actions():
    actions = load_profile().actions
    for action_id, (feature, command) in SAVE_COMMANDS.items():
        assert actions[action_id]["feature"] == feature
        assert actions[action_id]["command"] == command


async def _started(make_device, fixture="avc_x3900h"):
    dev, _session, telnet, _fx = make_device(fixture)
    await dev.async_discover()
    await dev.async_start()
    telnet.sent.clear()
    return dev, telnet


async def test_actions_follow_the_functions_the_receiver_advertises(make_device):
    dev, _telnet = await _started(make_device)
    assert dev.discovery.supports("Quick Select1")
    assert set(SAVE_COMMANDS) <= set(dev.supported_actions())
    dev.discovery.features = {f for f in dev.discovery.features if f != "Quick Select2"}
    supported = set(dev.supported_actions())
    assert "quick_select_1_save" in supported
    assert "quick_select_2_save" not in supported
    await dev.async_stop()


async def test_running_an_action_sends_exactly_its_command(make_device):
    dev, telnet = await _started(make_device)
    await dev.async_run_action("quick_select_3_save")
    assert telnet.sent == ["MSQUICK3 MEMORY"]
    await dev.async_stop()


async def test_an_unsupported_or_unknown_action_sends_nothing(make_device):
    dev, telnet = await _started(make_device)
    dev.discovery.features = set()
    await dev.async_run_action("quick_select_1_save")
    await dev.async_run_action("no_such_action")
    assert telnet.sent == []
    await dev.async_stop()


async def test_the_catalogue_has_a_button_per_supported_action(make_device):
    catalog = conftest.load_ha_module("catalog")
    dev, _telnet = await _started(make_device)
    keys = {e.key for e in catalog.build(dev) if e.platform == "button"}
    assert {f"button_{action_id}" for action_id in SAVE_COMMANDS} <= keys
    await dev.async_stop()


TUNER_COMMANDS = {
    "tuner_frequency_up": "TFANUP",
    "tuner_frequency_down": "TFANDOWN",
    "tuner_preset_up": "TPANUP",
    "tuner_preset_down": "TPANDOWN",
}


def test_the_profile_lists_the_tuner_step_actions():
    actions = load_profile().actions
    for action_id, command in TUNER_COMMANDS.items():
        assert actions[action_id]["feature"] == "TUNER"
        assert actions[action_id]["command"] == command


async def test_tuner_buttons_follow_the_tuner_function_and_send_their_command(make_device):
    dev, telnet = await _started(make_device)
    assert dev.discovery.supports("TUNER")
    assert set(TUNER_COMMANDS) <= set(dev.supported_actions())
    await dev.async_run_action("tuner_preset_up")
    assert telnet.sent == ["TPANUP"]
    dev.discovery.features = {f for f in dev.discovery.features if f != "TUNER"}
    assert not set(TUNER_COMMANDS) & set(dev.supported_actions())
    telnet.sent.clear()
    await dev.async_run_action("tuner_preset_up")
    assert telnet.sent == []
    await dev.async_stop()
