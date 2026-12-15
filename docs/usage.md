# Usage

## Dashboard device

| Entity | Type | Description |
|--------|------|-------------|
| `sensor.cashpilot_total_earnings` | Sensor | Current provider balances converted to USD, before sign-up bonus deductions |
| `sensor.cashpilot_today_earnings` | Sensor | Earnings for today (USD) |
| `sensor.cashpilot_month_earnings` | Sensor | Earnings for the current month (USD) |
| `sensor.cashpilot_active_services` | Sensor | Number of active services |
| `button.cashpilot_collect_earnings` | Button | Trigger manual earnings collection. Only on entries with write access: read-only entries have no button. |

When the dashboard reports no readings yet, the three earnings sensors show unknown. A measured zero still shows as zero.

### Put the figures on your dashboard

Home Assistant does not add these sensors to your Overview by itself. On the Overview, open the **⋮** menu, select **Edit overview**, then select **Add favourite** once for each sensor you want (search for CashPilotClub), and select **Save**. Favourite tiles can cut long names short, for example "CashPilotClub Tot…"; select a tile to see its full name.

If you made a dashboard of your own, you can also open the **CashPilotClub** device under **Settings > Devices & services**, select **Add to…**, then **Add to a dashboard**. On the automatic Overview this path stops with "please take control first", so use favourites there.

## Fleet sensors

Home Assistant adds both sensors if the CashPilotClub server reports fleet data when Home Assistant loads the integration. They can appear even if you haven't added any workers. Counts can be zero, and the server may count itself as one online worker.

| Entity | Type | Description |
|--------|------|-------------|
| `sensor.cashpilot_fleet_workers_online` | Sensor | Online fleet workers |
| `sensor.cashpilot_fleet_containers_running` | Sensor | Running fleet containers |

## Per-service devices (one device per deployed service)

New services appear on the next refresh, including their switches and restart buttons. Each service gets a device named after it. For example, the Honeygain device shows "Honeygain Balance" as `sensor.honeygain_balance`. In the table, `<service>` is the service name in lower case with spaces and punctuation turned into `_`.

| Entity | Type | Description |
|--------|------|-------------|
| `sensor.<service>_balance` | Sensor | Balance in the unit the service reports. If the currency is missing, the sensor uses USD. |
| `sensor.<service>_health_score` | Sensor | Health score (0-100%) |
| `sensor.<service>_uptime` | Sensor | Uptime percentage |
| `sensor.<service>_cpu` | Sensor | CPU usage (diagnostic) |
| `sensor.<service>_memory` | Sensor | Memory usage in MB (diagnostic) |
| `binary_sensor.<service>_running` | Binary Sensor | Whether the container is running |
| `switch.<service>` | Switch | Start / stop the service |
| `button.<service>_restart` | Button | Restart the service |
