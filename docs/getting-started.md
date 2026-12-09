# Getting started

## Prerequisites

- A running [CashPilotClub](https://github.com/GeiserX/CashPilot) server reachable from Home Assistant
- CashPilotClub login credentials (username and password)
- Home Assistant 2024.1.0 or later

## HACS (recommended)

CashPilotClub is in the HACS default store, so there is no custom repository to add.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GeiserX&repository=cashpilot-ha&category=integration)

1. Open HACS in Home Assistant
2. Search for **CashPilotClub** (named **CashPilot** up to version 1.1.3) and open it
3. Click **Download**
4. Restart Home Assistant

## Manual

1. Copy the `custom_components/cashpilot/` directory into your HA `config/custom_components/` folder
2. Restart Home Assistant

## Configuration

1. Go to **Settings > Devices & Services > Add Integration**
2. Search for **CashPilotClub** (**CashPilot** up to version 1.1.3)
3. Enter the URL of your CashPilotClub server (e.g., `http://cashpilot:8080`)
4. Enter your CashPilotClub username and password
5. Click **Submit**

## Polling interval

Data is refreshed every **5 minutes** by default. This is not user-configurable through the UI at this time.
