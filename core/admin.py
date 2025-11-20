from django.contrib import admin
from .models import *


admin.site.register([School, UserSchool, PermissionGroup, UserPermission, AuditLog, SystemConfig, Profile])
