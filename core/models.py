# core/models.py
from django.db import models
from django.contrib.auth.models import User

class School(models.Model):
    name = models.CharField(max_length=255)
    slogan= models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    address = models.TextField()
    phone = models.CharField(max_length=20)
    phone2 = models.CharField(max_length=20, null=True, blank=True)
    mobile = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    email2 = models.EmailField(null=True, blank=True)
    website = models.CharField(max_length=20, null=True, blank=True)
    established_date = models.DateField()
    is_active = models.BooleanField(default=True)
    logo = models.ImageField(upload_to='school_logos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'schools'

    def __str__(self):
        return self.name+"("+self.code+")"


class Profile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('parent', 'Parent'),
        ('teacher', 'Teacher'),
        ('admin', 'Administrator'),
        ('principal', 'Principal'),
        ('accountant', 'Accountant'),
        ('librarian', 'Librarian'),
        ('hr', 'HR Manager'),
        ('support', 'Support Staff'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True, null=True)
    phone2 = models.CharField(max_length=20, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    two_factor_enabled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'profile'

    
    def __str__(self):
        return self.user.username +"("+self.user.username+" "+self.user.last_name+")"
    

class UserSchool(models.Model):
    profile = models.ForeignKey(Profile,on_delete=models.CASCADE, related_name='profile_schools')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='school_profiles')
    is_active = models.BooleanField(default=True)
    joined_date = models.DateField(auto_now_add=True)
    
    class Meta:
        db_table = 'profile_schools'
        unique_together = ['profile', 'school']

class PermissionGroup(models.Model):
    name = models.CharField(max_length=100)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='sms_permission_groups')
    permissions = models.JSONField(default=dict)
    is_default = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'sms_permission_groups'
        unique_together = ['name', 'school']
    
    def __str__(self):
        return self.name

class UserPermission(models.Model):
    user_school = models.ForeignKey(UserSchool, on_delete=models.CASCADE, related_name='profile_permissions')
    permission_group = models.ForeignKey(PermissionGroup, on_delete=models.CASCADE)
    custom_permissions = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'profile_permissions'


class AuditLog(models.Model):
    ACTION_TYPES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('login', 'Login'),
        ('logout', 'Logout'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    profile = models.ForeignKey(Profile,on_delete=models.SET_NULL, null=True)
    school = models.ForeignKey(School, on_delete=models.CASCADE, null=True)
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'

class SystemConfig(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.JSONField()
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'system_config'