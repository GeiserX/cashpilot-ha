# Example automations

For each example, create a new automation under **Settings > Automations & scenes**. Open the **⋮** menu, choose **Edit in YAML**, and replace the editor contents with one example. Leave the `automation: !include automations.yaml` line in `configuration.yaml` unchanged.

Before saving, replace the placeholder `notify.mobile_app_phone` with your phone's notification action from the **Actions** tab of the developer tools (**Settings > Tools** on Home Assistant 2026.8 and later, **Settings > Developer tools** on 2026.2 to 2026.7, **Developer tools** in the sidebar before that). The `honeygain_*` entities require a deployed Honeygain service. For another service, use its [entity IDs](usage.md#per-service-devices-one-device-per-deployed-service) and update the alert text. Auto-restart also requires an admin key with **Read-only key** unchecked.

## Daily earnings notification

```yaml
alias: "CashPilotClub daily earnings summary"
trigger:
  - platform: time
    at: "22:00:00"
action:
  - service: notify.mobile_app_phone
    data:
      title: "CashPilotClub Earnings"
      message: >
        Today: ${{ states('sensor.cashpilot_today_earnings') }}
        Month: ${{ states('sensor.cashpilot_month_earnings') }}
        Total: ${{ states('sensor.cashpilot_total_earnings') }}
```

## Alert when a service goes down

```yaml
alias: "CashPilotClub service down alert"
trigger:
  - platform: state
    entity_id: binary_sensor.honeygain_running
    to: "off"
    for:
      minutes: 10
action:
  - service: notify.mobile_app_phone
    data:
      title: "CashPilotClub Alert"
      message: "Honeygain has been down for 10 minutes."
```

## Auto-restart unhealthy service

```yaml
alias: "CashPilotClub auto-restart low health"
trigger:
  - platform: numeric_state
    entity_id: sensor.honeygain_health_score
    below: 50
    for:
      minutes: 15
action:
  - service: button.press
    target:
      entity_id: button.honeygain_restart
```
