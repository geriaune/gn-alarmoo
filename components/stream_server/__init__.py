import re

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import uart
from esphome.const import CONF_ID, CONF_PORT, CONF_BUFFER_SIZE, __version__ as ESPHOME_VERSION

# ESPHome doesn't know the Stream abstraction yet, so hardcode to use a UART for now.

AUTO_LOAD = ["socket"]

DEPENDENCIES = ["uart", "network"]

MULTI_CONF = True

ns = cg.global_ns
StreamServerComponent = ns.class_("StreamServerComponent", cg.Component)


def _esphome_version():
    # (major, minor, patch) of the running ESPHome, e.g. "2026.9.0b1" -> (2026, 9, 0).
    # Replaces esphome.util.parse_esphome_version(), deprecated in ESPHome 2026.9
    # and removed in 2027.2.0. cv.require_esphome_version() only gates on a
    # minimum version, so it cannot express the version window used below.
    match = re.match(r"(\d+)\.(\d+)\.(\d+)", ESPHOME_VERSION)
    if match is None:
        return (0, 0, 0)
    return tuple(int(part) for part in match.groups())


def validate_buffer_size(buffer_size):
    if buffer_size & (buffer_size - 1) != 0:
        raise cv.Invalid("Buffer size must be a power of two.")
    return buffer_size


CONFIG_SCHEMA = cv.All(
    cv.require_esphome_version(2022, 3, 0),
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(StreamServerComponent),
            cv.Optional(CONF_PORT, default=6638): cv.port,
            cv.Optional(CONF_BUFFER_SIZE, default=128): cv.All(
                cv.positive_int, validate_buffer_size
            ),
        }
    )
    .extend(cv.COMPONENT_SCHEMA)
    .extend(uart.UART_DEVICE_SCHEMA),
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    cg.add(var.set_port(config[CONF_PORT]))
    cg.add(var.set_buffer_size(config[CONF_BUFFER_SIZE]))

    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)

    # ESPHome 2025.12-2026.2 only wake the main loop on UART RX when asked to.
    if (2025, 12, 0) <= _esphome_version() < (2026, 3, 0):
        uart.request_wake_loop_on_rx()
