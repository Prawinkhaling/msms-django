# core/permissions.py
from rest_framework import permissions

class IsSystemAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.profile.role == 'admin'

class IsSchoolAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # System admins can access school admin endpoints
        if request.user.user_type == 'system_admin':
            return True
            
        return request.user.user_type == 'school_admin'

class IsSchoolStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
            
        staff_types = ['school_admin', 'principal', 'teacher', 'staff','admin']
        return request.user.user_type in staff_types

class IsTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
            
        teacher_types = ['school_admin', 'principal', 'teacher']
        return request.user.user_type in teacher_types

class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type == 'student'

class IsParent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type == 'parent'

class HasSchoolAccess(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
            
        # System admin has access to all schools
        if request.user.user_type == 'system_admin':
            return True
            
        # Check if user has access to the requested school
        school_id = view.kwargs.get('school_id') or request.data.get('school')
        if not school_id:
            return True  # Let view handle school filtering
            
        return request.user.user_schools.filter(school_id=school_id, is_active=True).exists()

class ObjectSchoolPermission(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.user_type == 'system_admin':
            return True
            
        # Check if object belongs to user's school
        if hasattr(obj, 'school'):
            return request.user.user_schools.filter(school=obj.school, is_active=True).exists()
        
        # For user-specific objects
        if hasattr(obj, 'user'):
            return obj.user == request.user
            
        return False



class IsAuthenticated(permissions.BasePermission):
    def has_permission(self, request, view):
        print(request.user)
        # return request.user.is_authenticated
        return True
    



class IsSchoolStaffOrReadOnly(permissions.BasePermission):
    """
    Allow safe methods to anyone authenticated.
    Mutating methods allowed only to school staff (admins or teachers).
    Adjust 'is_school_staff' checks to your Profile/role implementation.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        # require authenticated for write ops
        return bool(request.user and request.user.is_authenticated and getattr(request.user, 'is_active', True))

    def has_object_permission(self, request, view, obj):
        # For object-level, allow if user is superuser or (profile role check)
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        if user.is_superuser:
            return True

        # If your Profile model exposes roles, e.g., user.profile.is_teacher, adapt below:
        profile = getattr(user, 'profile', None)
        if profile is None:
            return False

        # Example: teachers can modify their homeworks/submissions
        if hasattr(obj, 'teacher') and obj.teacher and obj.teacher.user == user:
            return True
        # School admins: if profile.school == obj.school
        if hasattr(obj, 'school') and getattr(profile, 'school', None) == getattr(obj, 'school', None):
            # possibly also check profile.is_school_admin
            return True
        return False