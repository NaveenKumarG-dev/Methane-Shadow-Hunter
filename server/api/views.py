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

@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def facilities_geojson(request):
    """Export facilities as GeoJSON FeatureCollection."""
    facilities = Facility.objects.all()
    features = []
    for f in facilities:
        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'Point',
                'coordinates': [float(f.longitude), float(f.latitude)],
            },
            'properties': {
                'id': f.pk,
                'facility_id': f.facility_id,
                'name': f.name,
                'type': f.type,
                'operator': f.operator,
                'status': f.status,
            },
        })
    return Response({
        'type': 'FeatureCollection',
        'features': features,
    })


@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def hotspots_geojson(request):
    """Export methane hotspots as GeoJSON FeatureCollection."""
    hotspots = MethaneHotspot.objects.all()
    features = []
    for h in hotspots:
        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'Point',
                'coordinates': [float(h.longitude), float(h.latitude)],
            },
            'properties': {
                'id': h.pk,
                'system_index': h.system_index,
                'count': h.count,
                'severity': h.severity,
            },
        })
    return Response({
        'type': 'FeatureCollection',
        'features': features,
    })


@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def attributions_geojson(request):
    """Export attributed emissions as GeoJSON with lines from plume→facility."""
    attributions = AttributedEmission.objects.select_related('facility', 'plume').all()
    features = []
    for a in attributions:
        # Plume point
        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'Point',
                'coordinates': [float(a.plume.longitude), float(a.plume.latitude)],
            },
            'properties': {
                'type': 'plume',
                'plume_id': a.plume.plume_id,
                'emission_rate_kg_hr': a.emission_rate_kg_hr,
                'confidence': a.confidence,
            },
        })
        # Line from plume to facility
        features.append({
            'type': 'Feature',
            'geometry': {
                'type': 'LineString',
                'coordinates': [
                    [float(a.plume.longitude), float(a.plume.latitude)],
                    [float(a.facility.longitude), float(a.facility.latitude)],
                ],
            },
            'properties': {
                'type': 'attribution_line',
                'distance_km': a.distance_km,
                'confidence': a.confidence,
                'facility_name': a.facility.name,
            },
        })
    return Response({
        'type': 'FeatureCollection',
        'features': features,
    })


# ─── DB-based Heatmap Fallback ────────────────────────────────────────────

@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def heatmap_fallback(request):
    return _on_hold()


# ─── Google Earth Engine Endpoints ─────────────────────────────────────────

@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def gee_ch4_tiles(request):
    """
    Return a GEE-generated tile URL for Sentinel-5P CH4 heatmap overlay.
    Query params:
        days  – number of days to average (default 30)
    """
    days = int(request.query_params.get('days', 30))

    print(f'\n[GEE-TILES] ─────────────────────────────────────────')
    print(f'[GEE-TILES] gee_ch4_tiles called  days={days}')
    try:
        from .gee_service import get_tile_url
        result = get_tile_url(days=days)
        print(f'[GEE-TILES] ✔ tile_url generated: {str(result.get("tile_url", ""))[:80]}...')
        print('[GEE-TILES] ─────────────────────────────────────────\n')
        return Response(result)
    except Exception as e:
        print(f'[GEE-TILES] ✗ FAILED  {type(e).__name__}: {e}')
        print('[GEE-TILES] ─────────────────────────────────────────\n')
        return Response(
            {'error': str(e), 'detail': 'GEE tile generation failed. Check Earth Engine authentication.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def gee_ch4_heatmap(request):
    """
    Return sampled CH4 points as [lat, lng, intensity] for leaflet.heat.
    Query params:
        days       – number of days to average (default 30)
        num_points – max sample points (default 1000)
        scale      – sampling resolution in metres (default 20000)
    """
    import logging as _logging
    _log = _logging.getLogger(__name__)

    days = int(request.query_params.get('days', 30))
    num_points = int(request.query_params.get('num_points', 1000))
    scale = int(request.query_params.get('scale', 20000))

    print(f'\n[GEE-HEATMAP] ───────────────────────────────────────')
    print(f'[GEE-HEATMAP] gee_ch4_heatmap called')
    print(f'[GEE-HEATMAP] Input params  days={days}  num_points={num_points}  scale={scale}')

    try:
        from .gee_service import get_heatmap_points
        result = get_heatmap_points(days=days, num_points=num_points, scale=scale)
        n_pts = len(result.get('points', []))
        _log.info('[GEE] ch4-heatmap: returned %d points', n_pts)
        print(f'[GEE-HEATMAP] ✔ GEE returned {n_pts} points')
        print(f'[GEE-HEATMAP] Stats  : {result.get("stats")}')
        if result.get('points'):
            print(f'[GEE-HEATMAP] Sample (first 3): {result["points"][:3]}')
        print('[GEE-HEATMAP] ───────────────────────────────────────\n')
        return Response(result)
    except TimeoutError as e:
        _log.warning('[GEE] ch4-heatmap timed out: %s', e)
        print(f'[GEE-HEATMAP] ✗ TIMEOUT after {e}')
        print('[GEE-HEATMAP] ───────────────────────────────────────\n')
        return Response(
            {'error': 'timeout', 'detail': str(e)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except Exception as e:
        _log.warning('[GEE] ch4-heatmap failed (%s): %s', type(e).__name__, e)
        import traceback as _tb
        print(f'[GEE-HEATMAP] ✗ EXCEPTION  {type(e).__name__}: {e}')
        print('[GEE-HEATMAP] Traceback:')
        print(_tb.format_exc())
        print('[GEE-HEATMAP] ───────────────────────────────────────\n')
        return Response(
            {'error': type(e).__name__, 'detail': str(e)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def gee_ch4_hotspots(request):
    """
    Detect CH4 anomaly hotspots from Sentinel-5P TROPOMI for an explicit date range.

    Query params:
        start_date – YYYY-MM-DD  (default: 7 days ago)
        end_date   – YYYY-MM-DD  (default: today)
        num_points – max sample points (default 1000)
        scale      – sampling resolution in metres (default 20000)

    Returns:
        {
            "hotspots": [ { id, latitude, longitude, ch4_ppb, anomaly_score, severity, priority, detected_at }, … ],
            "stats":    { mean, std, min, max, count, total_sampled },
            "tile_url": "https://earthengine.googleapis.com/…" | null,
            "start_date": "YYYY-MM-DD",
            "end_date":   "YYYY-MM-DD",
        }
    """
    from datetime import date, timedelta
    _today = date.today()
    default_start = (_today - timedelta(days=7)).strftime("%Y-%m-%d")
    default_end   = _today.strftime("%Y-%m-%d")

    start_date = request.query_params.get('start_date', default_start)
    end_date   = request.query_params.get('end_date',   default_end)
    num_points = int(request.query_params.get('num_points', 1000))
    scale      = int(request.query_params.get('scale',      20000))

    # Issue 15: Validate date format
    try:
        datetime.strptime(start_date, '%Y-%m-%d')
        datetime.strptime(end_date, '%Y-%m-%d')
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        from .gee_service import get_hotspots_by_dates
        result = get_hotspots_by_dates(
            start_date=start_date,
            end_date=end_date,
            num_points=num_points,
            scale=scale,
        )
        return Response(result)
    except Exception as e:
        return Response(
            {
                'error':  str(e),
                'detail': (
                    'GEE hotspot query failed. '
                    'Ensure Earth Engine is authenticated and the date range '
                    'falls within the Sentinel-5P TROPOMI archive (after May 2018).'
                ),
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


@api_view(['GET'])
@perm_classes_decorator([AllowAny])
def gee_company_analysis(request):
    """
    Company-centric CH4 analysis via Google Earth Engine.

    Accepts either a ``facility_id`` (database PK) to auto-resolve coordinates,
    or explicit ``lat`` / ``lng``.  Queries Sentinel-5P TROPOMI data within
    ``radius_km`` of that location for the given date range.

    Query params:
        facility_id – PK of a Facility (optional – overrides lat/lng)
        lat / lng   – centre coordinates (required if no facility_id)
        radius_km   – search radius in km (default 50)
        start_date  – YYYY-MM-DD  (default: 30 days ago)
        end_date    – YYYY-MM-DD  (default: today)
        num_points  – max sample points (default 1000)
        scale       – sampling resolution in metres (default 10000)

    Returns the same structure as ``get_hotspots_by_location`` plus a
    ``facility`` object when resolved from ``facility_id``.
    """
    from datetime import date, timedelta

    _today = date.today()
    default_start = (_today - timedelta(days=30)).strftime("%Y-%m-%d")
    default_end   = _today.strftime("%Y-%m-%d")

    facility_id = request.query_params.get('facility_id')
    lat         = request.query_params.get('lat')
    lng         = request.query_params.get('lng')
    start_date  = request.query_params.get('start_date', default_start)
    end_date    = request.query_params.get('end_date',   default_end)

    # Issue 6: Validate numeric parameters
    try:
        radius_km   = float(request.query_params.get('radius_km', 50))
        num_points  = int(request.query_params.get('num_points', 1000))
        scale       = int(request.query_params.get('scale',      10000))
    except (ValueError, TypeError):
        return Response(
            {'error': 'Invalid numeric parameters.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Issue 15: Validate date format
    try:
        datetime.strptime(start_date, '%Y-%m-%d')
        datetime.strptime(end_date, '%Y-%m-%d')
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    facility_data = None

    if facility_id:
        try:
            fac = Facility.objects.get(pk=facility_id)
        except Facility.DoesNotExist:
            return Response(
                {'error': f'Facility with id={facility_id} not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        lat = float(fac.latitude)
        lng = float(fac.longitude)
        facility_data = {
            'id':        fac.pk,
            'facility_id': fac.facility_id,
            'name':      fac.name,
            'operator':  fac.operator,
            'type':      fac.type,
            'state':     fac.state,
            'status':    fac.status,
            'latitude':  float(fac.latitude),
            'longitude': float(fac.longitude),
        }
    else:
        if not lat or not lng:
            return Response(
                {'error': 'Provide either facility_id or both lat & lng.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Issue 6: Validate lat/lng
        try:
            lat = float(lat)
            lng = float(lng)
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid lat/lng values.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

    try:
        from .gee_service import get_hotspots_by_location
        result = get_hotspots_by_location(
            center_lat=lat,
            center_lng=lng,
            radius_km=radius_km,
            start_date=start_date,
            end_date=end_date,
            num_points=num_points,
            scale=scale,
        )
        if facility_data:
            result['facility'] = facility_data
        return Response(result)
    except Exception as e:
        return Response(
            {
                'error':  str(e),
                'detail': (
                    'GEE company analysis failed. '
                    'Ensure Earth Engine is authenticated and the date range '
                    'falls within the Sentinel-5P TROPOMI archive (after May 2018).'
                ),
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


# ─── Helper functions ─────────────────────────────────────────────────────

def _haversine(lat1, lon1, lat2, lon2):
    """Haversine distance in km."""
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))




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
