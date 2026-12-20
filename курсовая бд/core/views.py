from django.contrib.auth import authenticate
from rest_framework import viewsets, generics, permissions, mixins
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.views import APIView
from .serializers import EstimateSerializer
from .pricing import calculate_estimate

from .models import (
    Area, WorkType, AreaType, Application, Expert,
    ScientificProject, MuseumExhibit, Contact
)
from .serializers import (
    RegisterSerializer, UserSerializer,
    AreaSerializer, WorkTypeSerializer, AreaTypeSerializer,
    ApplicationSerializer, ExpertSerializer,
    ScientificProjectSerializer, MuseumExhibitSerializer,
    ContactSerializer
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        phone = request.data.get('phone')
        password = request.data.get('password')
        user = authenticate(request, phone=phone, password=password)
        if not user:
            return Response({'detail': 'Invalid credentials'}, status=400)

        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        })


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or request.user.is_staff


class AreaViewSet(viewsets.ModelViewSet):
    queryset = Area.objects.all()
    serializer_class = AreaSerializer
    permission_classes = [IsAdminOrReadOnly]


class WorkTypeViewSet(viewsets.ModelViewSet):
    queryset = WorkType.objects.all()
    serializer_class = WorkTypeSerializer
    permission_classes = [IsAdminOrReadOnly]


class AreaTypeViewSet(viewsets.ModelViewSet):
    queryset = AreaType.objects.all()
    serializer_class = AreaTypeSerializer
    permission_classes = [IsAdminOrReadOnly]


class EstimateView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = EstimateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        estimate = calculate_estimate(**serializer.validated_data)
        return Response({key: str(value) for key, value in estimate.items()})


class ApplicationViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Application.objects.select_related('user', 'area', 'work_type', 'area_type').all()
        return Application.objects.select_related('user', 'area', 'work_type', 'area_type').filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ExpertViewSet(viewsets.ModelViewSet):
    queryset = Expert.objects.all()
    serializer_class = ExpertSerializer
    permission_classes = [IsAdminOrReadOnly]


class ScientificProjectViewSet(viewsets.ModelViewSet):
    queryset = ScientificProject.objects.all()
    serializer_class = ScientificProjectSerializer
    permission_classes = [IsAdminOrReadOnly]


class MuseumExhibitViewSet(viewsets.ModelViewSet):
    queryset = MuseumExhibit.objects.all()
    serializer_class = MuseumExhibitSerializer
    permission_classes = [IsAdminOrReadOnly]


class ContactViewSet(viewsets.ModelViewSet):
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer
    permission_classes = [IsAdminOrReadOnly]

