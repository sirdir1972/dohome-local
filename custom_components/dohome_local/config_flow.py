"""Set up a DoHome outlet by IP."""

from ipaddress import IPv4Address

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_HOST, CONF_NAME

from . import DOMAIN
from .api import DoHomeError, Outlet


class DoHomeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Configure a DoHome outlet."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                host = str(IPv4Address(user_input[CONF_HOST].strip()))
            except ValueError:
                errors[CONF_HOST] = "invalid_ip"
            else:
                try:
                    outlet = await self.hass.async_add_executor_job(
                        Outlet.discover, host
                    )
                except DoHomeError:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(outlet.device_id)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=outlet.name,
                        data={CONF_HOST: host, CONF_NAME: outlet.name},
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_HOST): str}),
            errors=errors,
        )
