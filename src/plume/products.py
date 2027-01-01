"""Separate provider disclosures from numerical scenarios and field decisions."""
from dataclasses import asdict
from src.data.catalog import Item
from src.validation import number
from .wind import aligned, select_archive


def provider_record(item: Item):
    """For parsed fixture-ch4-v1 records only. Retain even unknown provider uncertainty."""
    if not isinstance(item, Item):
        raise ValueError("expected_fixture_item")
    return dict(product="provider_fixture", collection="fixture-ch4-v1", units="kg/h", **asdict(item))


def independent_decision(field):
    """There is no approved instrument operator, external truth study or signed flux gate."""
    return dict(product="independent", rate_kg_h=None, interval=None, status="unavailable",
                reason="missing_field" if field is None else "unvalidated_operator")


def transport_control(event, archive, receptors, enhancements):
    """Disconnected synthetic point receptors. Coordinates are (lat, lon, height m)."""
    from .inversion import PlumeInverter
    unavailable = dict(status="unavailable", simulation_kg_h=None, independent_rate=None, interval=None)
    if enhancements is None:
        return dict(unavailable, reason="missing_field")
    try:
        wind = select_archive(event, archive)
        if wind is None:
            return dict(unavailable, reason="missing_transport")
        origin = event.latitude, event.longitude
        xyz = [(*aligned(origin, (lat, lon), wind.from_deg), number(z, 0, 1000))
               for lat, lon, z in receptors]
        if not xyz or len(xyz) != len(enhancements):
            raise ValueError
    except (ValueError, TypeError, AttributeError):
        return dict(unavailable, reason="invalid_transport_or_geometry")
    fit = PlumeInverter(stability_class=event.stability, min_iterations=0).invert(
        enhancements, *zip(*xyz), wind_speed=wind.speed_ms, source_height=event.height_m)
    return dict(status=fit.status, reason=fit.reason, simulation_kg_h=fit.estimated_Q_kg_hr,
                independent_rate=None, interval=None, event=asdict(event), weather=asdict(wind))
