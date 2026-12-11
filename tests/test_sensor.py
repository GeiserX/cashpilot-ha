"""Tests for CashPilot sensor platform."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.cashpilot.const import (
    DATA_FLEET,
    DATA_SERVICES,
    DATA_SUMMARY,
    DOMAIN,
)
from custom_components.cashpilot.sensor import (
    CashPilotActiveServicesSensor,
    CashPilotFleetContainersSensor,
    CashPilotFleetWorkersSensor,
    CashPilotMonthEarningsSensor,
    CashPilotServiceBalanceSensor,
    CashPilotServiceCpuSensor,
    CashPilotServiceHealthSensor,
    CashPilotServiceMemorySensor,
    CashPilotServiceUptimeSensor,
    CashPilotTodayEarningsSensor,
    CashPilotTotalEarningsSensor,
    async_setup_entry,
)

from .conftest import (
    ENTRY_ID,
    MOCK_FLEET,
    MOCK_SERVICES,
    MOCK_SUMMARY,
    make_coordinator_data,
    make_mock_coordinator,
)


# ---------------------------------------------------------------------------
# async_setup_entry
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_setup_entry_with_fleet_and_services():
    """Setup creates dashboard + fleet + per-service sensors."""
    coord = make_mock_coordinator()
    hass = MagicMock()
    hass.data = {DOMAIN: {ENTRY_ID: coord}}
    entry = MagicMock()
    entry.entry_id = ENTRY_ID

    added = []
    async_add_entities = MagicMock(side_effect=lambda entities: added.extend(entities))

    await async_setup_entry(hass, entry, async_add_entities)

    # 4 dashboard + 2 fleet + 5*2 per-service = 16
    assert len(added) == 16


@pytest.mark.asyncio
async def test_setup_entry_without_fleet():
    """No fleet sensors when fleet data is None."""
    data = make_coordinator_data(
        summary=MOCK_SUMMARY,
        services=MOCK_SERVICES,
        fleet=None,
    )
    coord = make_mock_coordinator(data=data)
    hass = MagicMock()
    hass.data = {DOMAIN: {ENTRY_ID: coord}}
    entry = MagicMock()
    entry.entry_id = ENTRY_ID

    added = []
    async_add_entities = MagicMock(side_effect=lambda entities: added.extend(entities))

    await async_setup_entry(hass, entry, async_add_entities)

    # 4 dashboard + 0 fleet + 5*2 per-service = 14
    assert len(added) == 14


@pytest.mark.asyncio
async def test_setup_entry_no_services():
    """Only dashboard sensors when no services."""
    data = make_coordinator_data(summary=MOCK_SUMMARY, fleet=MOCK_FLEET)
    coord = make_mock_coordinator(data=data)
    hass = MagicMock()
    hass.data = {DOMAIN: {ENTRY_ID: coord}}
    entry = MagicMock()
    entry.entry_id = ENTRY_ID

    added = []
    async_add_entities = MagicMock(side_effect=lambda entities: added.extend(entities))

    await async_setup_entry(hass, entry, async_add_entities)

    # 4 dashboard + 2 fleet = 6
    assert len(added) == 6


@pytest.mark.asyncio
async def test_setup_entry_skips_empty_slug():
    """Services with empty slug are skipped."""
    data = make_coordinator_data(
        summary=MOCK_SUMMARY,
        services=[{"slug": "", "name": "NoSlug"}, {"slug": "ok", "name": "OK"}],
    )
    coord = make_mock_coordinator(data=data)
    hass = MagicMock()
    hass.data = {DOMAIN: {ENTRY_ID: coord}}
    entry = MagicMock()
    entry.entry_id = ENTRY_ID

    added = []
    async_add_entities = MagicMock(side_effect=lambda entities: added.extend(entities))

    await async_setup_entry(hass, entry, async_add_entities)

    # 4 dashboard + 5*1 per-service = 9
    assert len(added) == 9


# ---------------------------------------------------------------------------
# Dashboard sensors: TotalEarnings
# ---------------------------------------------------------------------------


def test_total_earnings_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotTotalEarningsSensor(coord, ENTRY_ID)
    assert s._attr_unique_id == f"{ENTRY_ID}_total_earnings"


def test_total_earnings_value():
    coord = make_mock_coordinator()
    s = CashPilotTotalEarningsSensor(coord, ENTRY_ID)
    assert s.native_value == 42.50


def test_total_earnings_none():
    data = make_coordinator_data()
    coord = make_mock_coordinator(data=data)
    s = CashPilotTotalEarningsSensor(coord, ENTRY_ID)
    assert s.native_value is None


def test_total_earnings_icon():
    coord = make_mock_coordinator()
    s = CashPilotTotalEarningsSensor(coord, ENTRY_ID)
    assert s._attr_icon == "mdi:currency-usd"


# ---------------------------------------------------------------------------
# Dashboard sensors: TodayEarnings
# ---------------------------------------------------------------------------


def test_today_earnings_value():
    coord = make_mock_coordinator()
    s = CashPilotTodayEarningsSensor(coord, ENTRY_ID)
    assert s.native_value == 1.25


def test_today_earnings_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotTodayEarningsSensor(coord, ENTRY_ID)
    assert s._attr_unique_id == f"{ENTRY_ID}_today_earnings"


def test_today_earnings_extra_attrs_with_change():
    coord = make_mock_coordinator()
    s = CashPilotTodayEarningsSensor(coord, ENTRY_ID)
    attrs = s.extra_state_attributes
    assert attrs == {"change": 0.15}


def test_today_earnings_extra_attrs_no_change():
    data = make_coordinator_data(summary={"today": 1.0})
    coord = make_mock_coordinator(data=data)
    s = CashPilotTodayEarningsSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {}


# ---------------------------------------------------------------------------
# Dashboard sensors: MonthEarnings
# ---------------------------------------------------------------------------


def test_month_earnings_value():
    coord = make_mock_coordinator()
    s = CashPilotMonthEarningsSensor(coord, ENTRY_ID)
    assert s.native_value == 12.50


def test_month_earnings_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotMonthEarningsSensor(coord, ENTRY_ID)
    assert s._attr_unique_id == f"{ENTRY_ID}_month_earnings"


def test_month_earnings_extra_attrs_with_change():
    coord = make_mock_coordinator()
    s = CashPilotMonthEarningsSensor(coord, ENTRY_ID)
    attrs = s.extra_state_attributes
    assert attrs == {"change": 2.30}


def test_month_earnings_extra_attrs_no_change():
    data = make_coordinator_data(summary={"month": 5.0})
    coord = make_mock_coordinator(data=data)
    s = CashPilotMonthEarningsSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {}


# ---------------------------------------------------------------------------
# Dashboard sensors: ActiveServices
# ---------------------------------------------------------------------------


def test_active_services_value():
    coord = make_mock_coordinator()
    s = CashPilotActiveServicesSensor(coord, ENTRY_ID)
    assert s.native_value == 3


def test_active_services_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotActiveServicesSensor(coord, ENTRY_ID)
    assert s._attr_unique_id == f"{ENTRY_ID}_active_services"


def test_active_services_none():
    data = make_coordinator_data()
    coord = make_mock_coordinator(data=data)
    s = CashPilotActiveServicesSensor(coord, ENTRY_ID)
    assert s.native_value is None


# ---------------------------------------------------------------------------
# Fleet sensors: Workers
# ---------------------------------------------------------------------------


def test_fleet_workers_value():
    coord = make_mock_coordinator()
    s = CashPilotFleetWorkersSensor(coord, ENTRY_ID)
    assert s.native_value == 2


def test_fleet_workers_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotFleetWorkersSensor(coord, ENTRY_ID)
    assert s._attr_unique_id == f"{ENTRY_ID}_fleet_workers_online"


def test_fleet_workers_none_when_no_fleet():
    data = make_coordinator_data(fleet=None)
    coord = make_mock_coordinator(data=data)
    s = CashPilotFleetWorkersSensor(coord, ENTRY_ID)
    assert s.native_value is None


def test_fleet_workers_extra_attrs():
    coord = make_mock_coordinator()
    s = CashPilotFleetWorkersSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {"total_workers": 3}


def test_fleet_workers_extra_attrs_no_fleet():
    data = make_coordinator_data(fleet=None)
    coord = make_mock_coordinator(data=data)
    s = CashPilotFleetWorkersSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {}


def test_fleet_workers_extra_attrs_no_total():
    data = make_coordinator_data(fleet={"online_workers": 1})
    coord = make_mock_coordinator(data=data)
    s = CashPilotFleetWorkersSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {}


# ---------------------------------------------------------------------------
# Fleet sensors: Containers
# ---------------------------------------------------------------------------


def test_fleet_containers_value():
    coord = make_mock_coordinator()
    s = CashPilotFleetContainersSensor(coord, ENTRY_ID)
    assert s.native_value == 10


def test_fleet_containers_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotFleetContainersSensor(coord, ENTRY_ID)
    assert s._attr_unique_id == f"{ENTRY_ID}_fleet_containers_running"


def test_fleet_containers_none_when_no_fleet():
    data = make_coordinator_data(fleet=None)
    coord = make_mock_coordinator(data=data)
    s = CashPilotFleetContainersSensor(coord, ENTRY_ID)
    assert s.native_value is None


def test_fleet_containers_extra_attrs():
    coord = make_mock_coordinator()
    s = CashPilotFleetContainersSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {"total_containers": 12}


def test_fleet_containers_extra_attrs_no_fleet():
    data = make_coordinator_data(fleet=None)
    coord = make_mock_coordinator(data=data)
    s = CashPilotFleetContainersSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {}


def test_fleet_containers_extra_attrs_no_total():
    data = make_coordinator_data(fleet={"running_containers": 5})
    coord = make_mock_coordinator(data=data)
    s = CashPilotFleetContainersSensor(coord, ENTRY_ID)
    assert s.extra_state_attributes == {}


# ---------------------------------------------------------------------------
# Per-service: Balance
# ---------------------------------------------------------------------------


def test_service_balance_value():
    coord = make_mock_coordinator()
    s = CashPilotServiceBalanceSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s.native_value == 15.0


def test_service_balance_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotServiceBalanceSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s._attr_unique_id == f"{ENTRY_ID}_honeygain_balance"


def test_service_balance_missing_slug():
    coord = make_mock_coordinator()
    s = CashPilotServiceBalanceSensor(coord, ENTRY_ID, "missing", "Missing")
    assert s.native_value is None


# ---------------------------------------------------------------------------
# Per-service: HealthScore
# ---------------------------------------------------------------------------


def test_service_health_value():
    coord = make_mock_coordinator()
    s = CashPilotServiceHealthSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s.native_value == 95.0


def test_service_health_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotServiceHealthSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s._attr_unique_id == f"{ENTRY_ID}_honeygain_health_score"


def test_service_health_missing_slug():
    coord = make_mock_coordinator()
    s = CashPilotServiceHealthSensor(coord, ENTRY_ID, "missing", "Missing")
    assert s.native_value is None


# ---------------------------------------------------------------------------
# Per-service: Uptime
# ---------------------------------------------------------------------------


def test_service_uptime_value():
    coord = make_mock_coordinator()
    s = CashPilotServiceUptimeSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s.native_value == 99.5


def test_service_uptime_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotServiceUptimeSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s._attr_unique_id == f"{ENTRY_ID}_honeygain_uptime"


def test_service_uptime_missing_slug():
    coord = make_mock_coordinator()
    s = CashPilotServiceUptimeSensor(coord, ENTRY_ID, "missing", "Missing")
    assert s.native_value is None


# ---------------------------------------------------------------------------
# Per-service: CPU
# ---------------------------------------------------------------------------


def test_service_cpu_value():
    coord = make_mock_coordinator()
    s = CashPilotServiceCpuSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s.native_value == 2.5


def test_service_cpu_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotServiceCpuSensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s._attr_unique_id == f"{ENTRY_ID}_honeygain_cpu"


def test_service_cpu_missing_slug():
    coord = make_mock_coordinator()
    s = CashPilotServiceCpuSensor(coord, ENTRY_ID, "missing", "Missing")
    assert s.native_value is None


def test_service_cpu_invalid_value():
    """CPU with non-numeric value returns None."""
    data = make_coordinator_data(
        services=[{"slug": "test", "name": "Test", "cpu": "bad"}]
    )
    coord = make_mock_coordinator(data=data)
    s = CashPilotServiceCpuSensor(coord, ENTRY_ID, "test", "Test")
    assert s.native_value is None


def test_service_cpu_none_value():
    """CPU with None value returns None."""
    data = make_coordinator_data(
        services=[{"slug": "test", "name": "Test", "cpu": None}]
    )
    coord = make_mock_coordinator(data=data)
    s = CashPilotServiceCpuSensor(coord, ENTRY_ID, "test", "Test")
    assert s.native_value is None


def test_service_cpu_no_key():
    """CPU absent from data returns None."""
    data = make_coordinator_data(
        services=[{"slug": "test", "name": "Test"}]
    )
    coord = make_mock_coordinator(data=data)
    s = CashPilotServiceCpuSensor(coord, ENTRY_ID, "test", "Test")
    assert s.native_value is None


# ---------------------------------------------------------------------------
# Per-service: Memory
# ---------------------------------------------------------------------------


def test_service_memory_string():
    """Memory parsed from '150.5 MB' string."""
    coord = make_mock_coordinator()
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s.native_value == 150.5


def test_service_memory_numeric():
    """Memory from numeric value."""
    coord = make_mock_coordinator()
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "earnapp", "EarnApp")
    assert s.native_value == 50.0


def test_service_memory_unique_id():
    coord = make_mock_coordinator()
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "honeygain", "Honeygain")
    assert s._attr_unique_id == f"{ENTRY_ID}_honeygain_memory"


def test_service_memory_missing_slug():
    coord = make_mock_coordinator()
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "missing", "Missing")
    assert s.native_value is None


def test_service_memory_invalid_string():
    """Memory with non-numeric string returns None."""
    data = make_coordinator_data(
        services=[{"slug": "test", "name": "Test", "memory": "unknown"}]
    )
    coord = make_mock_coordinator(data=data)
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "test", "Test")
    assert s.native_value is None


def test_service_memory_lowercase_mb():
    """Memory parsed from '100 mb' (lowercase)."""
    data = make_coordinator_data(
        services=[{"slug": "test", "name": "Test", "memory": "100 mb"}]
    )
    coord = make_mock_coordinator(data=data)
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "test", "Test")
    assert s.native_value == 100.0


def test_service_memory_float_value():
    """Memory from float value."""
    data = make_coordinator_data(
        services=[{"slug": "test", "name": "Test", "memory": 75.5}]
    )
    coord = make_mock_coordinator(data=data)
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "test", "Test")
    assert s.native_value == 75.5


def test_service_memory_empty_string():
    """Memory from empty string returns default (empty string after strip)."""
    data = make_coordinator_data(
        services=[{"slug": "test", "name": "Test", "memory": ""}]
    )
    coord = make_mock_coordinator(data=data)
    s = CashPilotServiceMemorySensor(coord, ENTRY_ID, "test", "Test")
    assert s.native_value is None


# ---------------------------------------------------------------------------
# Dynamic service discovery
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_dynamic_service_discovery():
    """New services added after setup trigger entity creation."""
    data = make_coordinator_data(
        summary=MOCK_SUMMARY,
        services=[MOCK_SERVICES[0]],  # Only honeygain initially
    )
    coord = make_mock_coordinator(data=data)
    hass = MagicMock()
    hass.data = {DOMAIN: {ENTRY_ID: coord}}
    entry = MagicMock()
    entry.entry_id = ENTRY_ID

    added = []
    async_add_entities = MagicMock(side_effect=lambda entities: added.extend(entities))

    await async_setup_entry(hass, entry, async_add_entities)

    # Initially: 4 dashboard + 5 per-service (honeygain only) = 9
    assert len(added) == 9

    # Simulate new service appearing in coordinator data
    coord.data[DATA_SERVICES] = list(MOCK_SERVICES)  # Now includes earnapp

    # Trigger the listener
    assert len(coord._listeners) == 1
    coord._listeners[0]()

    # 5 new sensors for earnapp
    assert len(added) == 14


# ---------------------------------------------------------------------------
# Service balance currency and precision
# ---------------------------------------------------------------------------


def _balance_sensor(svc: dict) -> CashPilotServiceBalanceSensor:
    coord = make_mock_coordinator(data=make_coordinator_data(services=[svc]))
    return CashPilotServiceBalanceSensor(coord, ENTRY_ID, svc["slug"], "Test")


def test_service_balance_native_currency_unit():
    """A service paying in MYST reports MYST, not USD."""
    s = _balance_sensor({"slug": "mysterium", "balance": 1.2345, "currency": "MYST"})
    assert s.native_unit_of_measurement == "MYST"
    assert s.suggested_display_precision > 2


def test_service_balance_xmr_precision():
    """XMR balances are tiny, so two decimals would show 0.00."""
    s = _balance_sensor({"slug": "xmrig", "balance": 0.000123, "currency": "XMR"})
    assert s.native_unit_of_measurement == "XMR"
    assert s.suggested_display_precision >= 6


def test_service_balance_usd_two_decimals():
    """USD balances keep two decimals."""
    s = _balance_sensor({"slug": "honeygain", "balance": 15.0, "currency": "USD"})
    assert s.native_unit_of_measurement == "USD"
    assert s.suggested_display_precision == 2


def test_service_balance_missing_currency_falls_back_to_usd():
    """Rows without a currency (older CashPilot) stay USD."""
    s = _balance_sensor({"slug": "honeygain", "balance": 15.0})
    assert s.native_unit_of_measurement == "USD"
    assert s.suggested_display_precision == 2


def test_service_balance_empty_currency_falls_back_to_usd():
    """A null or empty currency falls back to USD."""
    s = _balance_sensor({"slug": "honeygain", "balance": 15.0, "currency": None})
    assert s.native_unit_of_measurement == "USD"
    s = _balance_sensor({"slug": "honeygain", "balance": 15.0, "currency": ""})
    assert s.native_unit_of_measurement == "USD"


def test_service_balance_unknown_slug_falls_back_to_usd():
    """A service no longer in the data still reports a unit."""
    coord = make_mock_coordinator(data=make_coordinator_data(services=[]))
    s = CashPilotServiceBalanceSensor(coord, ENTRY_ID, "gone", "Gone")
    assert s.native_unit_of_measurement == "USD"
    assert s.suggested_display_precision == 2


@pytest.mark.asyncio
async def test_listener_removed_on_unload():
    """The discovery listener is registered for removal on unload."""
    coord = make_mock_coordinator()
    hass = MagicMock()
    hass.data = {DOMAIN: {ENTRY_ID: coord}}
    entry = MagicMock()
    entry.entry_id = ENTRY_ID

    await async_setup_entry(hass, entry, MagicMock())

    assert len(coord._listeners) == 1
    entry.async_on_unload.assert_called_once()
    entry.async_on_unload.call_args.args[0]()
    assert coord._listeners == []


@pytest.mark.parametrize(
    "sensor_cls",
    [CashPilotTotalEarningsSensor, CashPilotTodayEarningsSensor, CashPilotMonthEarningsSensor],
)
def test_no_readings_is_distinct_from_a_measured_zero(sensor_cls):
    summary = {"total": 0, "today": 0, "month": 0, "has_readings": False}
    coord = make_mock_coordinator(data=make_coordinator_data(summary=summary))
    sensor = sensor_cls(coord, ENTRY_ID)
    assert sensor.native_value is None
    coord.data[DATA_SUMMARY]["has_readings"] = True
    assert sensor.native_value == 0
    del coord.data[DATA_SUMMARY]["has_readings"]  # Older servers omit this field.
    assert sensor.native_value == 0
