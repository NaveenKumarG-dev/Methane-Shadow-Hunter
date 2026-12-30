"""All SMS dispatch and retries are suspended, including direct legacy calls."""


def _send_sms(body: str, max_retries: int = 3) -> bool:
    return False


def send_detection_alert(hotspot) -> bool:
    return False


def send_detections_batch(hotspots: list, run_pk=None) -> dict:
    return {
        "sent": 0,
        "failed": 0,
        "total": len(hotspots),
        "suppressed": len(hotspots),
        "reason": "operational_hold",
    }


def send_pipeline_summary(run, stats: dict) -> bool:
    return False
