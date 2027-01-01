from django.contrib import admin
from .models import (
    Facility,
    MethaneHotspot,
    DetectedHotspot,
    PlumeObservation,
    AttributedEmission,
    InversionResult,
    SimulatedFit,
    TaskingRequest,
    AuditReport,
    PipelineRun,
)


class HistoricalAdmin(admin.ModelAdmin):
    """Historical products have no generic admin surface, even for staff."""

    def has_module_permission(self, request):
        return False

    def has_view_permission(self, request, obj=None):
        return False

    has_change_permission = has_delete_permission = has_view_permission

    def has_add_permission(self, request):
        return False


@admin.register(Facility)
class FacilityAdmin(HistoricalAdmin):
    list_display = ['facility_id', 'name', 'type', 'operator', 'state', 'status']
    list_filter = ['type', 'operator', 'status']
    search_fields = ['facility_id', 'name', 'operator']


@admin.register(MethaneHotspot)
class MethaneHotspotAdmin(HistoricalAdmin):
    list_display = ['system_index', 'count', 'severity', 'latitude', 'longitude']
    list_filter = ['severity']
    # Issue 20: Add search fields for large datasets
    search_fields = ['system_index', 'severity']


@admin.register(DetectedHotspot)
class DetectedHotspotAdmin(HistoricalAdmin):
    list_display = ['hotspot_id', 'priority', 'anomaly_score', 'severity', 'requires_highres']
    list_filter = ['priority', 'severity', 'requires_highres']
    # Issue 20: Add search fields for large datasets
    search_fields = ['hotspot_id', 'severity']


@admin.register(PlumeObservation)
class PlumeObservationAdmin(HistoricalAdmin):
    list_display = ['plume_id', 'emission_rate_kg_hr', 'wind_speed_ms', 'sector', 'is_synthetic']
    list_filter = ['sector', 'is_synthetic']


@admin.register(AttributedEmission)
class AttributedEmissionAdmin(HistoricalAdmin):
    list_display = ['plume', 'facility', 'distance_km', 'confidence', 'emission_rate_kg_hr']
    list_filter = ['confidence']


@admin.register(SimulatedFit)
class SimulationAdmin(HistoricalAdmin):
    list_display = ["__str__"]


@admin.register(InversionResult)
class InversionResultAdmin(HistoricalAdmin):
    list_display = ['__str__']
    list_filter = ['converged']
    # Issue 20: Add search fields for large datasets
    search_fields = ['estimated_q_kg_hr']


@admin.register(TaskingRequest)
class TaskingRequestAdmin(HistoricalAdmin):
    list_display = ['request_id', 'satellite', 'priority', 'status']
    list_filter = ['satellite', 'priority', 'status']


@admin.register(AuditReport)
class AuditReportAdmin(HistoricalAdmin):
    list_display = ['report_id', 'facility', 'emission_rate_kg_hr', 'risk_level', 'confidence']
    list_filter = ['risk_level', 'confidence']
    search_fields = ['report_id', 'facility__name']


@admin.register(PipelineRun)
class PipelineRunAdmin(HistoricalAdmin):
    list_display = ['id', 'mode', 'status', 'total_hotspots', 'attributions_count', 'reports_count', 'started_at']
    list_filter = ['status', 'mode']
