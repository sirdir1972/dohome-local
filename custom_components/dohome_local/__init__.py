"""DoHome Local integration."""

from datetime import timedelta
import logging

from homeassistant.const import CONF_HOST, CONF_NAME, Platform
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DoHomeError, Outlet

DOMAIN = "dohome_local"
_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SWITCH]


async def async_setup_entry(hass, entry):
    """Set up the outlet."""
    outlet = Outlet(entry.data[CONF_HOST], entry.data[CONF_NAME], entry.unique_id)

    async def update():
        try:
            return await hass.async_add_executor_job(outlet.read)
        except DoHomeError as err:
            raise UpdateFailed(str(err)) from err

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        config_entry=entry,
        name=outlet.name,
        update_interval=timedelta(seconds=10),
        update_method=update,
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator, outlet
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    """Unload the outlet."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
