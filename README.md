# Brisk Water (VEVOR Smart Water Valve)

Custom Home Assistant integration for VEVOR / BriskWater (`BSK_BR`) smart water shutoff valves and monitors via the BriskWorld API (`interface.briskworld.com`).

## Entities Provided
- **Water Valve (`switch`)** — Reports open (`on`) / closed (`off`) from `data01` and sends control commands via `/devSta/setValve/app` *(see note below)*.
- **Temperature (`sensor`)** — Water temperature parsed from `data04` (tenths of Kelvin converted to `K`, automatically displayed in your HA unit system).
- **Water Usage (`sensor`)** — Total water consumption in gallons from `data10`.
- **Flow Rate (`sensor`)** — Live water flow rate in `L/h` from `data0B`.

> **Note on Valve Control:** `/devSta/getState/app` is verified against the BriskWater iOS app. If your firmware uses a different endpoint/payload for opening or closing the valve than `/devSta/setValve/app`, capture a single Open/Close call with `mitmproxy`/`Charles` and update `API_SET_VALVE_PATH` / `set_valve()` in `custom_components/brisk_water/api.py`.
