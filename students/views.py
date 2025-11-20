from django.shortcuts import render

# students/views.py
from rest_framework import viewsets
from core.permissions import IsStudent, IsParent, IsTeacher, HasSchoolAccess
from .models import *

class StudentDashboardViewSet(viewsets.ViewSet):
    permission_classes = [IsStudent | IsParent]
    
    def list(self, request):
        # Student/Parent specific dashboard data
        if request.user.user_type == 'student':
            student = request.user.student_profile
            data = {
                'upcoming_homework': [],
                'recent_grades': [],
                'attendance': [],
            }
        else:  # Parent
            parent = request.user.parent_profile
            children = parent.children.all()
            data = {
                'children_progress': [],
                'school_announcements': [],
            }
        return Response(data)

class TeacherStudentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsTeacher & HasSchoolAccess]
    
    def get_queryset(self):
        # Teachers can only see students from their school
        return Student.objects.filter(
            user__user_schools__school__in=self.request.user.user_schools.values('school')
        )
