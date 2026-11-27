"""Expose a DoHome outlet as a switch."""

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN
from .api import DoHomeError


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up the outlet switch."""
    coordinator, outlet = entry.runtime_data
    async_add_entities([DoHomeSwitch(coordinator, outlet)])


class DoHomeSwitch(CoordinatorEntity, SwitchEntity):
    """Switch with relay state read from the outlet."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_device_class = SwitchDeviceClass.OUTLET

    def __init__(self, coordinator, outlet):
        super().__init__(coordinator)
        self._outlet = outlet
        self._attr_unique_id = outlet.device_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, outlet.device_id)},
            name=outlet.name,
            manufacturer="DOIT",
            model="DoHome Smart Plug",
        )

    @property
    def is_on(self):
        """Return the last confirmed state."""
        return self.coordinator.data

    async def async_turn_on(self, **kwargs):
        await self._set_power(True)

    async def async_turn_off(self, **kwargs):
        await self._set_power(False)

    async def _set_power(self, is_on):
        try:
            state = await self.hass.async_add_executor_job(self._outlet.set_power, is_on)
        except DoHomeError as err:
            await self.coordinator.async_request_refresh()
            raise HomeAssistantError(str(err)) from err
        self.coordinator.async_set_updated_data(state)
