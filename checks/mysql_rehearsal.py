"""Run directly with Python on Windows. Never reads application DB settings."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time

import MySQLdb

ROOT = Path(__file__).resolve().parents[1]
MYSQLD = Path("C:/Program Files/MySQL/MySQL Server 8.0/bin/mysqld.exe")
# Synthetic rehearsal budgets only. No data loss at the snapshot boundary.
RESTORE_SECONDS = 120


@contextmanager
def disposable(directory):
    data = directory / "data"
    password = secrets.token_hex(32)
    startup = directory / "init.sql"
    startup.write_text(
        f"CREATE USER 'rehearsal'@'127.0.0.1' IDENTIFIED BY '{password}';\n"
        "GRANT ALL ON *.* TO 'rehearsal'@'127.0.0.1';\n", encoding="ascii")
    args = [str(MYSQLD), "--no-defaults", f"--datadir={data.as_posix()}",
            "--skip-log-bin", "--mysqlx=OFF", "--secure-file-priv=NULL",
            "--local-infile=OFF", "--innodb-buffer-pool-size=32M"]
    with (directory / "bootstrap.log").open("wb") as log:
        subprocess.run(args + ["--initialize"], stdout=log, stderr=log, check=True, timeout=120)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        process = subprocess.Popen(args + ["--bind-address=127.0.0.1", "--skip-name-resolve",
                                   f"--port={port}", f"--init-file={startup.as_posix()}"],
                                   stdout=log, stderr=log)
        admin = None
        try:
            for _ in range(150):
                if process.poll() is not None:
                    raise RuntimeError("Disposable server exited during startup")
                try:
                    admin = MySQLdb.connect(host="127.0.0.1", port=port, user="rehearsal",
                                            passwd=password, connect_timeout=2)
                    break
                except MySQLdb.Error as exc:
                    if exc.args[0] not in (2002, 2003):
                        raise RuntimeError(f"Disposable connection error {exc.args[0]}") from None
                    time.sleep(.2)
            if admin is None:
                raise TimeoutError("Disposable server not ready")
            cursor = admin.cursor()
            cursor.execute("SELECT @@datadir, @@port, VERSION()")
            actual, bound, version = cursor.fetchone()
            if not data.samefile(actual) or bound != port:
                raise RuntimeError("Instance mismatch")
            print("Verified disposable MySQL", version, flush=True)
            cursor.execute("CREATE DATABASE rehearsal CHARACTER SET utf8mb4")
            try:
                yield dict(ENGINE="django.db.backends.mysql", HOST="127.0.0.1", PORT=port,
                           USER="rehearsal", PASSWORD=password, NAME="rehearsal")
            finally:
                cursor.execute("SHUTDOWN")
                process.wait(timeout=30)
        finally:
            if admin:
                admin.close()
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=20)


def seed():
    from api import jobs
    from api.decisions import Decision, save_draft, summary
    from api.replay import ingest
    from api.models import (PipelineRun, Facility, MethaneHotspot, DetectedHotspot,
                            PlumeObservation, AttributedEmission, InversionResult,
                            AuditReport, TaskingRequest)
    from api.inventory import stage, promote
    location = dict(latitude=0, longitude=75)
    site = dict(facility_id="f", name="Fixture", type="well", operator="Test", **location)
    promote(stage([site]), expected=None)
    facility = Facility.objects.create(**site)
    run = PipelineRun.objects.create(mode="demo")
    raw = MethaneHotspot.objects.create(system_index="raw", count=3, **location)
    event = DetectedHotspot.objects.create(hotspot_id="event", source_hotspot=raw, ch4_count=3,
        severity="Low", anomaly_score=1, pipeline_run=run, **location)
    TaskingRequest.objects.create(request_id="task", hotspot=event, pipeline_run=run, **location)
    plume = PlumeObservation.objects.create(plume_id="plume", emission_rate_kg_hr=1, wind_speed_ms=3,
        wind_direction_deg=270, pipeline_run=run, **location)
    link = AttributedEmission.objects.create(plume=plume, facility=facility, distance_km=0,
        confidence="Low", emission_rate_kg_hr=1, pipeline_run=run)
    InversionResult.objects.create(attribution=link, estimated_q_kg_hr=1, estimated_q_kg_s=1/3600,
        ci_lower_kg_hr=0, ci_upper_kg_hr=2, final_loss=1, n_iterations=2, pipeline_run=run)
    AuditReport.objects.create(report_id="draft", facility=facility, attribution=link, pipeline_run=run,
        emission_rate_kg_hr=1, risk_level="LOW", confidence="Low", report_markdown="Fixture")
    replay = ingest("restore", [dict(location, source="fixture", granule="pass", provider_id="one",
                                   origin="simulation", severity="Low", requires_task=True)])
    jobs.submit(replay.pk, "restore")
    job = jobs.claim()
    jobs.checkpoint(job.pk, job.token, lambda _: Decision("converged", 5, 4, (3, 7)))
    fit = summary(replay.pk, "restore")["decisions"][0]
    save_draft(replay.pk, fit["id"], 1, b"private fixture")


def _interrupt(config, stage, stamp):
    """Child process. Exit without cleanup while an isolated transaction is open."""
    from server import test_settings
    test_settings.DATABASES = {"default": config}
    os.environ["DJANGO_SETTINGS_MODULE"] = "server.test_settings"
    import django
    django.setup()
    from django.db import transaction
    from api import jobs
    from api.decisions import Decision
    from api.replay import ingest
    if stage == "import":
        with transaction.atomic():
            ingest("crash-import", [dict(source="fixture", granule="pass", provider_id="retry",
                                        origin="simulation", severity="Low", requires_task=True,
                                        latitude=1, longitude=2)])
            os._exit(37)
    job = jobs.claim(clock=lambda: stamp)
    if not job or job.version != stage:
        raise RuntimeError("Unexpected claim")
    with transaction.atomic():
        jobs.checkpoint(job.pk, job.token, lambda _: Decision("converged", 5, 4), clock=lambda: stamp)
        os._exit(37)


def restart_checks(config):
    from multiprocessing import get_context
    from django.utils.timezone import now
    from api import jobs
    from api.decisions import Decision
    from api.models import SimulationRun, SimulatedFit, FixtureObservation
    from unittest.mock import Mock

    def interrupt(stage, stamp):
        worker = get_context("spawn").Process(target=_interrupt, args=(config, stage, stamp))
        worker.start()
        worker.join(45)
        if worker.is_alive():
            worker.terminate()
            worker.join()
            raise TimeoutError("Rehearsal worker timeout")
        if worker.exitcode != 37:
            raise RuntimeError("Interruption point not reached")

    interrupt("import", now())
    if SimulationRun.objects.count() != 1 or FixtureObservation.objects.count() != 1:
        raise RuntimeError("Partial acquisition survived worker loss")
    for stage in ("persistence", "finalization"):
        stamp = now()
        job = jobs.submit(SimulationRun.objects.get().pk, stage, clock=lambda: stamp)
        solve = Mock(return_value=Decision("converged", 5, 4))
        if stage == "finalization":
            first = jobs.claim(clock=lambda: stamp)
            jobs.checkpoint(first.pk, first.token, solve, clock=lambda: stamp)
            stamp += jobs.LEASE
        interrupt(stage, stamp)
        stamp += jobs.LEASE
        recovered = jobs.claim(clock=lambda: stamp)
        if recovered.pk != job.pk:
            raise RuntimeError("Recovery claimed the wrong job")
        while recovered.state == "running":
            recovered = jobs.checkpoint(job.pk, recovered.token, solve, clock=lambda: stamp)
        if (recovered.state != "completed" or solve.call_count != 1
                or SimulatedFit.objects.filter(version=stage).count() != 1):
            raise RuntimeError("Restart reconciliation failed")
    print("Worker exit verified at import, persistence and finalization. No duplicate decisions.")


def rehearse(config, directory):
    sys.path[:0] = [str(ROOT / "server"), str(ROOT)]
    from server import test_settings
    test_settings.DATABASES = {"default": config}
    os.environ["DJANGO_SETTINGS_MODULE"] = "server.test_settings"
    import django
    django.setup()
    from django.core.management import call_command
    from django.db import connection
    from server.runner import RequiredRunner
    from verify import GROUPS
    if RequiredRunner(interactive=False).run_tests(GROUPS["integration"][1:]):
        raise RuntimeError("Integration failure")
    call_command("migrate", interactive=False, verbosity=0)
    seed()
    snapshot = directory / "fixture.json"
    call_command("dumpdata", "api", output=str(snapshot), verbosity=0)
    import json
    original = json.loads(snapshot.read_bytes())
    if len(original) != 18:
        raise RuntimeError("Unexpected snapshot size")
    start = time.monotonic()
    with connection.cursor() as cursor:
        cursor.execute("CREATE DATABASE restored CHARACTER SET utf8mb4")
    connection.close()
    connection.settings_dict["NAME"] = "restored"
    call_command("migrate", interactive=False, verbosity=0)
    call_command("loaddata", str(snapshot), verbosity=0)
    connection.check_constraints()
    restored = directory / "restored.json"
    call_command("dumpdata", "api", output=str(restored), verbosity=0)
    elapsed = time.monotonic() - start
    if restored.read_bytes() != snapshot.read_bytes() or elapsed > RESTORE_SECONDS:
        raise RuntimeError("Recovery criteria failed")
    print(f"Restored {len(original)} records with matching keys and bytes in {elapsed:.2f}s")
    print("Synthetic fixture SHA256", sha256(restored.read_bytes()).hexdigest())
    from api import jobs
    from api.models import ReplayJob, SimulatedFit
    from unittest.mock import Mock
    old = ReplayJob.objects.get()
    stamp = old.expires
    recovered = jobs.claim(clock=lambda: stamp)
    solver = Mock(side_effect=AssertionError("Unexpected recomputation"))
    done = jobs.checkpoint(recovered.pk, recovered.token, solver, clock=lambda: stamp)
    if done.state != "completed" or solver.called or SimulatedFit.objects.count() != 1:
        raise RuntimeError("Invalid checkpoint recovery")
    connection.close()
    print("Finalized a recovered lease without recomputing the fit.")
    restart_checks(dict(config, NAME="restored"))
    connection.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="methane-check-") as folder:
        with disposable(Path(folder)) as database:
            rehearse(database, Path(folder))
