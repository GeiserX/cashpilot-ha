# Getting started

## Prerequisites

- A running [CashPilotClub](https://github.com/GeiserX/CashPilot) server reachable from Home Assistant
- A CashPilotClub API key (`CASHPILOT_READONLY_API_KEY` for sensors only, or `CASHPILOT_ADMIN_API_KEY` for full control; works even when CAPTCHA is enabled) — or legacy login credentials
- Home Assistant 2024.1.0 or later

## HACS (recommended)

CashPilotClub is in the HACS default store, so there is no custom repository to add.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GeiserX&repository=cashpilot-ha&category=integration)

1. Open HACS in Home Assistant
2. Search for **CashPilotClub** (named **CashPilot** up to version 1.1.3) and open it
3. Click **Download**
4. Restart Home Assistant

## Manual

1. On any computer with git, run `git clone https://github.com/GeiserX/cashpilot-ha.git`. This gets the newest code; HACS installs the latest release.
2. In the Home Assistant configuration folder (next to `configuration.yaml`), create `custom_components/` if it doesn't exist.
3. Copy the entire `cashpilot-ha/custom_components/cashpilot/` folder into `custom_components/` (for example over SSH or Samba) so you have `custom_components/cashpilot/manifest.json`.
4. Go to **Settings > System**, select the power icon, then **Restart Home Assistant**.

## Configuration

1. Go to **Settings > Devices & Services > Add Integration**
2. Search for **CashPilotClub** (**CashPilot** up to version 1.1.3)
3. Enter the URL of your CashPilotClub server (defaults to the Home Assistant add-on address `http://3d49c7be-cashpilotclub:8080`; users running the dashboard-only add-on should enter `http://3d49c7be-cashpilotclub-dashboard:8080` by hand)
4. Enter your `CASHPILOT_READONLY_API_KEY` (leave **Read-only key** checked for sensors only), or `CASHPILOT_ADMIN_API_KEY` (uncheck **Read-only key** for buttons and switches)
   > **Note:** Admin controls (buttons and switches) with an API key require a CashPilotClub server that serves `GET /api/mode` to admin keys (every CashPilotClub 3.x release does). After setup, check the **CashPilotClub** device page for the **Collect earnings** button to verify write access. If the mode probe failed transiently during setup, the entry is saved as read-only and reloading it keeps that flag; remove and re-add the integration (or re-authenticate) once the server is healthy to enable buttons and switches. Read-only sensors work either way.
5. Click **Submit**

## Polling interval

Data is refreshed every **5 minutes** by default. This is not user-configurable through the UI at this time.
