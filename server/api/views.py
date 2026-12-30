"""Suspended API views. The service URL boundary returns an evidence hold."""

from src.containment import resolve_policy, unavailable
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2

from django.db.models import Count, Avg

from rest_framework import viewsets, status, filters
from rest_framework.decorators import api_view, action, permission_classes as perm_classes_decorator
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django_filters.rest_framework import DjangoFilterBackend

from .models import (
    Facility,
    MethaneHotspot,
    DetectedHotspot,
    PlumeObservation,
    AttributedEmission,
    InversionResult,
    TaskingRequest,
    AuditReport,
    PipelineRun,
)
from .serializers import (
    FacilitySerializer,
    FacilityListSerializer,
    MethaneHotspotSerializer,
    DetectedHotspotSerializer,
    PlumeObservationSerializer,
    AttributedEmissionSerializer,
    AttributedEmissionDetailSerializer,
    InversionResultSerializer,
    TaskingRequestSerializer,
    AuditReportSerializer,
    AuditReportListSerializer,
    PipelineRunSerializer,
    PipelineRunDetailSerializer,
    RegisterSerializer,
    LoginSerializer,
)


# ─── Facility ViewSet ──────────────────────────────────────────────────────

class FacilityViewSet(viewsets.ModelViewSet):
    """
    CRUD endpoints for oil & gas facilities.

    GET  /api/facilities/          → list all
    GET  /api/facilities/<pk>/     → detail
    POST /api/facilities/          → create
    GET  /api/facilities/by_type/  → group by type
    GET  /api/facilities/by_operator/ → group by operator
    GET  /api/facilities/nearby/?lat=&lon=&radius_km= → geo search
    """
    queryset = Facility.objects.all()
    serializer_class = FacilitySerializer
    permission_classes = [AllowAny]  # Read-heavy endpoint; frontend needs public access
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'operator', 'state', 'status', 'country']
    search_fields = ['name', 'operator', 'facility_id']
    ordering_fields = ['name', 'operator', 'type', 'created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return FacilityListSerializer
        return FacilitySerializer

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Facility count grouped by type."""
        data = (
            Facility.objects.values('type')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        return Response(list(data))

    @action(detail=False, methods=['get'])
    def by_operator(self, request):
        """Facility count grouped by operator."""
        data = (
            Facility.objects.values('operator')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        return Response(list(data))

    @action(detail=False, methods=['get'])
    def nearby(self, request):
        """Find facilities near a given lat/lon within radius_km."""
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        raw_radius = request.query_params.get('radius_km', 10)

        if not lat or not lon:
            return Response(
                {'error': 'lat and lon query parameters are required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Issue 6: Validate numeric parameters
        try:
            lat = float(lat)
            lon = float(lon)
            radius_km = float(raw_radius)
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid numeric parameters. lat, lon, and radius_km must be valid numbers.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Issue 4: Bounding-box pre-filter to avoid loading ALL facilities
        lat_range = radius_km / 111.0  # ~111 km per degree latitude
        lon_range = radius_km / (111.0 * cos(radians(lat))) if cos(radians(lat)) != 0 else radius_km / 111.0
        facilities = Facility.objects.filter(
            latitude__range=(lat - lat_range, lat + lat_range),
            longitude__range=(lon - lon_range, lon + lon_range),
        )
        results = []
        for f in facilities:
            dist = _haversine(lat, lon, float(f.latitude), float(f.longitude))
            if dist <= radius_km:
                data = FacilityListSerializer(f).data
                data['distance_km'] = round(dist, 3)
                results.append(data)

        results.sort(key=lambda x: x['distance_km'])
        return Response(results)


# ─── Methane Hotspot ViewSet ───────────────────────────────────────────────

class MethaneHotspotViewSet(viewsets.ModelViewSet):
    """Raw Sentinel-5P methane hotspot observations."""
    queryset = MethaneHotspot.objects.all()
    serializer_class = MethaneHotspotSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['severity', 'label']
    ordering_fields = ['count', 'latitude', 'longitude']

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Summary statistics for methane hotspots."""
        qs = MethaneHotspot.objects.all()
        total = qs.count()
        if total == 0:
            return Response({'total': 0})

        severe = qs.filter(severity='Severe').count()
        moderate = qs.filter(severity='Moderate').count()
        low = qs.filter(severity='Low').count()

        from django.db.models import Max, Min
        agg = qs.aggregate(
            max_count=Max('count'),
            min_count=Min('count'),
            avg_count=Avg('count'),
            min_lat=Min('latitude'),
            max_lat=Max('latitude'),
            min_lon=Min('longitude'),
            max_lon=Max('longitude'),
        )

        return Response({
            'total_hotspots': total,
            'severe_count': severe,
            'moderate_count': moderate,
            'low_count': low,
            'max_count': agg['max_count'],
            'min_count': agg['min_count'],
            'avg_count': round(float(agg['avg_count']), 2),
            'lat_range': [float(agg['min_lat']), float(agg['max_lat'])],
            'lon_range': [float(agg['min_lon']), float(agg['max_lon'])],
        })


# ─── Detected Hotspot ViewSet ─────────────────────────────────────────────

class DetectedHotspotViewSet(viewsets.ModelViewSet):
    """Anomaly-filtered detected hotspots."""
    queryset = DetectedHotspot.objects.all()
    serializer_class = DetectedHotspotSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['priority', 'severity', 'requires_highres', 'pipeline_run']
    ordering_fields = ['priority', 'anomaly_score', 'ch4_count']


# ─── Plume Observation ViewSet ─────────────────────────────────────────────

class PlumeObservationViewSet(viewsets.ModelViewSet):
    """CarbonMapper plume observations."""
    queryset = PlumeObservation.objects.all()
    serializer_class = PlumeObservationSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['sector', 'is_synthetic', 'pipeline_run']
    ordering_fields = ['emission_rate_kg_hr', 'wind_speed_ms', 'observed_at']


# ─── Attributed Emission ViewSet ──────────────────────────────────────────

class AttributedEmissionViewSet(viewsets.ModelViewSet):
    """Spatial join results: plume → facility attribution."""
    queryset = AttributedEmission.objects.select_related('facility', 'plume').all()
    serializer_class = AttributedEmissionSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['confidence', 'facility', 'pipeline_run']
    ordering_fields = ['emission_rate_kg_hr', 'distance_km']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AttributedEmissionDetailSerializer
        return AttributedEmissionSerializer

    @action(detail=False, methods=['get'])
    def metrics(self, request):
        return _on_hold()


# ─── Inversion Result ViewSet ─────────────────────────────────────────────

class InversionResultViewSet(viewsets.ModelViewSet):
    """Gaussian plume inversion results."""
    queryset = InversionResult.objects.select_related('attribution').all()
    serializer_class = InversionResultSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['converged', 'pipeline_run']
    ordering_fields = ['estimated_q_kg_hr', 'error_pct']

    @action(detail=False, methods=['get'])
    def accuracy(self, request):
        return _on_hold()


# ─── Tasking Request ViewSet ──────────────────────────────────────────────

class TaskingRequestViewSet(viewsets.ModelViewSet):
    """Satellite tasking requests."""
    queryset = TaskingRequest.objects.all()
    serializer_class = TaskingRequestSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['satellite', 'priority', 'status', 'pipeline_run']
    ordering_fields = ['priority', 'requested_at']


# ─── Audit Report ViewSet ─────────────────────────────────────────────────

class AuditReportViewSet(viewsets.ModelViewSet):
    """Compliance audit reports."""
    queryset = AuditReport.objects.select_related('facility').all()
    serializer_class = AuditReportSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['risk_level', 'confidence', 'facility', 'pipeline_run']
    search_fields = ['report_id', 'facility__name', 'executive_summary']
    ordering_fields = ['emission_rate_kg_hr', 'risk_level', 'generated_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return AuditReportListSerializer
        return AuditReportSerializer


# ─── Pipeline Run ViewSet ─────────────────────────────────────────────────

class PipelineRunViewSet(viewsets.ModelViewSet):
    """Pipeline execution tracking."""
    queryset = PipelineRun.objects.all()
    serializer_class = PipelineRunSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'mode']
    ordering_fields = ['started_at', 'status']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PipelineRunDetailSerializer
        return PipelineRunSerializer

    @action(detail=True, methods=['get'])
    def results(self, request, pk=None):
        """Full results for a pipeline run."""
        run = self.get_object()
        return Response(PipelineRunDetailSerializer(run).data)


# ─── Pipeline Trigger ──────────────────────────────────────────────────────

class PipelineTriggerView(APIView):
    def post(self, request):
        return _on_hold()


def _run_pipeline_background(run_pk, mode, use_llm=False):
    """Fail closed for stale dispatches. Never update a quarantined run."""
    return unavailable(resolve_policy(mode, use_llm), "shared_history_paused")


def _on_hold():
    return Response(unavailable(resolve_policy("blocked")), status=status.HTTP_503_SERVICE_UNAVAILABLE)


class DashboardSummaryView(APIView):
    def get(self, request):
        return _on_hold()


class DashboardTrendView(APIView):
    def get(self, request):
        return _on_hold()


# ─── GeoJSON Export Endpoints ─────────────────────────────────────────────

# All legacy map and export surfaces remain unavailable even if re-included.
@api_view(["GET"])
@perm_classes_decorator([AllowAny])
def heatmap_fallback(request):
    return _on_hold()


facilities_geojson = hotspots_geojson = attributions_geojson = heatmap_fallback
gee_ch4_tiles = gee_ch4_heatmap = gee_ch4_hotspots = gee_company_analysis = heatmap_fallback


class RegisterView(APIView):
    """User registration endpoint."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                'message': 'Account created successfully.',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """User login endpoint."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password'],
        )
        if user is None:
            return Response(
                {'errors': {'non_field_errors': ['Invalid username or password.']}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if not user.is_active:
            return Response(
                {'errors': {'non_field_errors': ['This account has been deactivated.']}},
                status=status.HTTP_403_FORBIDDEN,
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                'message': 'Login successful.',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                },
            },
            status=status.HTTP_200_OK,
        )
