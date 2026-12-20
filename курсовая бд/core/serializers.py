from rest_framework import serializers
from decimal import Decimal
from .pricing import calculate_estimate
from .models import (
    User, OtpCode, Area, WorkType, AreaType, Application,
    Expert, ScientificProject, MuseumExhibit, Contact
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'last_name', 'first_name', 'phone', 'role', 'created_at']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'last_name', 'first_name', 'phone', 'password']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class OtpCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OtpCode
        fields = '__all__'


class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = '__all__'


class WorkTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkType
        fields = '__all__'


class AreaTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AreaType
        fields = '__all__'


class ApplicationSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    area_name = serializers.CharField(source='area.name', read_only=True)
    work_type_name = serializers.CharField(source='work_type.name', read_only=True)
    area_type_name = serializers.CharField(source='area_type.name', read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at', 'user', 'status', 'admin_comment', 'estimated_min', 'estimated_max']

    def create(self, validated_data):
        estimate = calculate_estimate(**{key: validated_data.get(key) for key in ('area', 'work_type', 'area_type', 'area_size', 'size_unit')})
        return super().create({**validated_data, **estimate})


class EstimateSerializer(serializers.Serializer):
    area = serializers.PrimaryKeyRelatedField(queryset=Area.objects.all(), required=False, allow_null=True)
    location_lat = serializers.DecimalField(max_digits=10, decimal_places=7, required=False, allow_null=True)
    location_lng = serializers.DecimalField(max_digits=11, decimal_places=7, required=False, allow_null=True)
    work_type = serializers.PrimaryKeyRelatedField(queryset=WorkType.objects.all())
    area_type = serializers.PrimaryKeyRelatedField(queryset=AreaType.objects.all())
    area_size = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal('0.01'))
    size_unit = serializers.ChoiceField(choices=Application.SIZE_UNIT_CHOICES)


class ExpertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expert
        fields = '__all__'


class ScientificProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScientificProject
        fields = '__all__'


class MuseumExhibitSerializer(serializers.ModelSerializer):
    class Meta:
        model = MuseumExhibit
        fields = '__all__'


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = '__all__'

    def validate(self, attrs):
        low = attrs.get('min_cost', self.instance.min_cost if self.instance else 0)
        high = attrs.get('max_cost', self.instance.max_cost if self.instance else 0)
        if low < 0 or high < low:
            raise serializers.ValidationError('Тарифы должны быть неотрицательными; максимум не меньше минимума.')
        return attrs
