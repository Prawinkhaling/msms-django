from rest_framework import serializers
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import School
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Add custom claims
        token['username'] = user.username
        token['email'] = user.email
        
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Add extra responses
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
        }
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(allow_null=False)
    password = serializers.CharField(allow_null=False)


class SchoolSerializer(serializers.ModelSerializer):
    """
    Serializer for School model with comprehensive validation
    """
    
    class Meta:
        model = School
        fields = [
            'id', 'name', 'slogan', 'code', 'address', 'phone', 'phone2',
            'mobile', 'email', 'email2', 'website', 'established_date',
            'is_active', 'logo', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_code(self, value):
        """
        Validate school code - ensure it's unique and properly formatted
        """
        if not value.strip():
            raise serializers.ValidationError("School code cannot be empty")
        
        # Check uniqueness on create/update
        if self.instance:
            # Update scenario - exclude current instance
            if School.objects.filter(code=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("A school with this code already exists")
        else:
            # Create scenario
            if School.objects.filter(code=value).exists():
                raise serializers.ValidationError("A school with this code already exists")
        
        return value.strip().upper()
    
    def validate_email(self, value):
        """Validate primary email format"""
        if value:
            try:
                validate_email(value)
            except ValidationError:
                raise serializers.ValidationError("Enter a valid email address")
        return value
    
    def validate_email2(self, value):
        """Validate secondary email format"""
        if value:
            try:
                validate_email(value)
            except ValidationError:
                raise serializers.ValidationError("Enter a valid secondary email address")
        return value
    
    def validate_established_date(self, value):
        """Ensure established date is not in the future"""
        from django.utils import timezone
        if value > timezone.now().date():
            raise serializers.ValidationError("Established date cannot be in the future")
        return value
    
    def create(self, validated_data):
        """Create school instance with validated data"""
        return School.objects.create(**validated_data)
    
    def update(self, instance, validated_data):
        """Update school instance with validated data"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance