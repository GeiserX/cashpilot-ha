# Example automations

## Daily earnings notification

```yaml
automation:
  - alias: "CashPilotClub daily earnings summary"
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
automation:
  - alias: "CashPilotClub service down alert"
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
automation:
  - alias: "CashPilotClub auto-restart low health"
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
