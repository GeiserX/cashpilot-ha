<p align="center">
  <img src="https://raw.githubusercontent.com/GeiserX/cashpilot-ha/main/docs/images/banner.svg" alt="CashPilot for Home Assistant" width="900"/>
</p>

# CashPilot for Home Assistant

[![GitHub Release](https://img.shields.io/github/v/release/GeiserX/cashpilot-ha)](https://github.com/GeiserX/cashpilot-ha/releases)
[![Tests](https://github.com/GeiserX/cashpilot-ha/actions/workflows/tests.yml/badge.svg)](https://github.com/GeiserX/cashpilot-ha/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/GeiserX/cashpilot-ha)](https://github.com/GeiserX/cashpilot-ha/blob/main/LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/GeiserX/cashpilot-ha)](https://github.com/GeiserX/cashpilot-ha)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)

A Home Assistant custom integration that monitors your [CashPilot](https://github.com/GeiserX/CashPilot) passive income dashboard. Track earnings, service health, and manage containers directly from HA.

<p align="center">
  <img src="https://raw.githubusercontent.com/GeiserX/cashpilot-ha/main/docs/images/device-page.png" alt="The CashPilot device page in Home Assistant: total, today and month earnings, active services, fleet workers and a Collect earnings button" width="700"/>
</p>

## Features

- **Earnings overview** -- total, today, and monthly earnings as sensors
- **Per-service monitoring** -- balance, health score, uptime, CPU, and memory for every deployed service
- **Service control** -- start, stop, and restart individual services via switches and buttons
- **Fleet overview** -- online workers and running containers (if fleet mode is configured)
- **Manual collection** -- trigger an earnings refresh on demand
- **Refreshes every 5 minutes** -- see [polling interval](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/getting-started.md#polling-interval)

## Quick start

1. In HACS, search for **CashPilot**, download it and restart Home Assistant. Or open it in HACS directly:

   [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GeiserX&repository=cashpilot-ha&category=integration)

2. Go to **Settings > Devices & Services > Add Integration** and pick **CashPilot**.
3. Enter the URL of your CashPilot instance (e.g., `http://cashpilot:8080`) and your CashPilot username and password.

Needs Home Assistant 2024.1.0 or later and a [CashPilot](https://github.com/GeiserX/CashPilot) instance it can reach. Manual install and details are in [Getting started](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/getting-started.md).

## Documentation

- [Getting started](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/getting-started.md): prerequisites, HACS, manual install, configuration, polling interval
- [Usage](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/usage.md): every sensor, switch and button, per device
- [Example automations](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/automations.md): daily earnings notification, service down alert, auto-restart
- [Development](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/development.md): tests and coverage
- [Related projects](https://github.com/GeiserX/cashpilot-ha/blob/main/docs/related.md): the CashPilot family and other Home Assistant integrations by GeiserX

Bugs and feature requests go to the [issue tracker](https://github.com/GeiserX/cashpilot-ha/issues).

## Support this project

**Disclosure.** The links in the list below are affiliate links: if you sign up through them, the maintainer earns a commission at no extra cost to you.

- [Hostinger VPS](https://www.hostinger.com/vps-hosting?REFERRALCODE=ZETQINFOOMAB): 20% off your first plan with code `ZETQINFOOMAB`, for a VPS to run CashPilot and Home Assistant. Most earning services need a residential IP, so on a VPS only the services that accept datacenter IPs earn there.
- [Railway](https://railway.com?referralCode=QfZlHJ): $20 of starter credit when you move to a paid plan, to host the CashPilot dashboard with no server to look after.
- [Seeed Studio](https://www.seeedstudio.com/?ref=z9chjIn): Home Assistant Green and single-board computers to run Home Assistant. Its referral promotions vary and are not always on.

See every offer and more ways to support GeiserX at [geiserx.github.io/referrals](https://geiserx.github.io/referrals/).

A star on GitHub helps other people find the project. You can also back the work on [GitHub Sponsors](https://github.com/sponsors/geiserx), [Patreon](https://www.patreon.com/geiser) or [Buy Me a Coffee](https://www.buymeacoffee.com/geiser).

## License

[GPL-3.0-or-later](https://github.com/GeiserX/cashpilot-ha/blob/main/LICENSE)
