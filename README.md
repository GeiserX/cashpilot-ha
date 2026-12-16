<p align="center">
  <img src="https://raw.githubusercontent.com/GeiserX/cashpilot-ha/main/docs/images/banner.svg" alt="CashPilotClub for Home Assistant" width="900"/>
</p>

# CashPilotClub for Home Assistant

[![GitHub Release](https://img.shields.io/github/v/release/GeiserX/cashpilot-ha)](https://github.com/GeiserX/cashpilot-ha/releases)
[![Tests](https://github.com/GeiserX/cashpilot-ha/actions/workflows/tests.yml/badge.svg)](https://github.com/GeiserX/cashpilot-ha/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/GeiserX/cashpilot-ha)](https://github.com/GeiserX/cashpilot-ha/blob/main/LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/GeiserX/cashpilot-ha)](https://github.com/GeiserX/cashpilot-ha)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)

A Home Assistant custom integration that monitors your [CashPilotClub](https://github.com/GeiserX/CashPilot) passive income dashboard. Track earnings, service health, and manage containers directly from HA.

CashPilot is now CashPilotClub. Only the name changed: the integration domain stays `cashpilot`, and your entities and automations keep their ids.

<p align="center">
  <img src="https://raw.githubusercontent.com/GeiserX/cashpilot-ha/main/docs/images/device-page.png" alt="The CashPilotClub device page in Home Assistant: total, today and month earnings, active services and fleet workers. The Collect earnings button shows only on entries with write access; read-only entries have no button." width="700"/>
</p>

## Features

- **Earnings overview** -- total, today, and monthly earnings as sensors
- **Per-service monitoring** -- balance, health score, uptime, CPU, and memory for every deployed service
- **Service control** -- start, stop, and restart individual services via switches and buttons
- **Fleet overview** -- online workers and running containers when the server reports fleet data as Home Assistant loads the integration
- **Manual collection** -- trigger an earnings refresh on demand
- **Refreshes every 5 minutes** -- see [polling interval](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/getting-started.md#polling-interval)

## Quick start

1. In HACS, search for **CashPilotClub** (named **CashPilot** up to version 1.1.3), download it and restart Home Assistant. Or open it in HACS directly:

   [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GeiserX&repository=cashpilot-ha&category=integration)

2. Go to **Settings > Devices & Services > Add Integration** and pick **CashPilotClub** (**CashPilot** up to version 1.1.3).
3. Enter your server URL (for example, `http://cashpilot:8080`) and an API key. For sensors only, use `CASHPILOT_READONLY_API_KEY` and leave **Read-only key** checked. For buttons and switches too, use `CASHPILOT_ADMIN_API_KEY`, uncheck **Read-only key**, and verify the **Collect earnings** button appears on the device page (see [Getting started](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/getting-started.md#configuration) if write controls are missing).

Needs Home Assistant 2024.1.0 or later and a [CashPilotClub](https://github.com/GeiserX/CashPilot) server it can reach. No Docker host for the server? On Home Assistant OS, the [CashPilotClub add-ons](https://github.com/GeiserX/cashpilotclub-ha-addons) run it on the same machine as Home Assistant, and this integration then shows its earnings as sensors. Manual install and details are in [Getting started](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/getting-started.md).

## Documentation

- [Getting started](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/getting-started.md): prerequisites, HACS, manual install, configuration, polling interval
- [Usage](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/usage.md): every sensor, switch and button, per device
- [Example automations](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/automations.md): daily earnings notification, service down alert, auto-restart
- [Development](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/development.md): tests and coverage
- [Related projects](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/related.md): the CashPilotClub family and other Home Assistant integrations by GeiserX

Bugs and feature requests go to the [issue tracker](https://github.com/GeiserX/cashpilot-ha/issues). Questions and ideas: [GitHub Discussions](https://github.com/GeiserX/CashPilot/discussions) or the [Discord server](https://discord.gg/UzsZYAh2yk).

## Useful tools & discounts

If you are growing the fleet that CashPilotClub tracks, these tools and discounts pair well with this integration:

- **[Seeed Studio](https://www.seeedstudio.com/?ref=z9chjIn)** — Home Assistant Green and single-board computers to run Home Assistant next to your CashPilotClub workers.
- **[FreshMiners](https://freshminers.com/?ref=35)** — miners and homelab hardware shipped from the EU, for more devices earning in CashPilotClub.
- **[CoinTracking](https://cointracking.info?ref=G962413)** — crypto tax reports and portfolio tracking for what your CashPilotClub services pay out; **10% off** paid plans with code `G962413`.
- **[CoinLedger](https://coinledger.io?fpr=yzipn7)** — crypto tax reports built from your wallet and exchange history; **10% off** with code `CRYPTOTAX10`.
- **[Better Stack](https://betterstack.com/?ref=b-kcns)** — uptime monitoring and alerts for your CashPilotClub dashboard and workers.
- More tools and discounts across GeiserX projects: **[geiserx.github.io/referrals](https://geiserx.github.io/referrals/)**.

<sub>Some links above may be affiliate links — if you use them, the author may earn a small commission at no extra cost to you, which helps keep this project maintained. Direct support: [GitHub Sponsors](https://github.com/sponsors/geiserx) · [Buy Me a Coffee](https://www.buymeacoffee.com/geiser).</sub>

## License

[GPL-3.0-or-later](https://github.com/GeiserX/cashpilot-ha/blob/main/LICENSE)
