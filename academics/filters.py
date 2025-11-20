# academics/filters.py
import django_filters
from django_filters import rest_framework as filters
from .models import (
    AcademicYear, GradeLevel, Section, Subject, 
    TeacherAssignment, ExamType, Exam, HomeworkSubmission
)

class AcademicYearFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    is_current = django_filters.BooleanFilter(field_name='is_current')
    start_date = django_filters.DateFilter(field_name='start_date')
    start_date_gte = django_filters.DateFilter(field_name='start_date', lookup_expr='gte')
    start_date_lte = django_filters.DateFilter(field_name='start_date', lookup_expr='lte')
    end_date = django_filters.DateFilter(field_name='end_date')
    end_date_gte = django_filters.DateFilter(field_name='end_date', lookup_expr='gte')
    end_date_lte = django_filters.DateFilter(field_name='end_date', lookup_expr='lte')
    
    class Meta:
        model = AcademicYear
        fields = ['name', 'is_current', 'start_date', 'end_date']

class GradeLevelFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    code = django_filters.CharFilter(field_name='code', lookup_expr='icontains')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    
    class Meta:
        model = GradeLevel
        fields = ['name', 'code', 'is_active']

class SectionFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    grade_level = django_filters.NumberFilter(field_name='grade_level__id')
    grade_level_name = django_filters.CharFilter(field_name='grade_level__name', lookup_expr='icontains')
    class_teacher = django_filters.NumberFilter(field_name='class_teacher__id')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    capacity_min = django_filters.NumberFilter(field_name='capacity', lookup_expr='gte')
    capacity_max = django_filters.NumberFilter(field_name='capacity', lookup_expr='lte')
    
    class Meta:
        model = Section
        fields = ['name', 'grade_level', 'class_teacher', 'is_active', 'capacity']

class SubjectFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    code = django_filters.CharFilter(field_name='code', lookup_expr='icontains')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    has_theory = django_filters.BooleanFilter(field_name='has_theory')
    has_practical = django_filters.BooleanFilter(field_name='has_practical')
    
    class Meta:
        model = Subject
        fields = ['name', 'code', 'is_active', 'has_theory', 'has_practical']

class TeacherAssignmentFilter(django_filters.FilterSet):
    teacher = django_filters.NumberFilter(field_name='teacher__id')
    teacher_name = django_filters.CharFilter(field_name='teacher__user__full_name', lookup_expr='icontains')
    subject = django_filters.NumberFilter(field_name='subject__id')
    subject_name = django_filters.CharFilter(field_name='subject__name', lookup_expr='icontains')
    section = django_filters.NumberFilter(field_name='section__id')
    section_name = django_filters.CharFilter(field_name='section__name', lookup_expr='icontains')
    academic_year = django_filters.NumberFilter(field_name='academic_year__id')
    academic_year_name = django_filters.CharFilter(field_name='academic_year__name', lookup_expr='icontains')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    
    class Meta:
        model = TeacherAssignment
        fields = ['teacher', 'subject', 'section', 'academic_year', 'is_active']

class ExamTypeFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    code = django_filters.CharFilter(field_name='code', lookup_expr='icontains')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    weightage_min = django_filters.NumberFilter(field_name='weightage', lookup_expr='gte')
    weightage_max = django_filters.NumberFilter(field_name='weightage', lookup_expr='lte')
    
    class Meta:
        model = ExamType
        fields = ['name', 'code', 'is_active', 'weightage']

class ExamFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    exam_type = django_filters.NumberFilter(field_name='exam_type__id')
    exam_type_name = django_filters.CharFilter(field_name='exam_type__name', lookup_expr='icontains')
    academic_year = django_filters.NumberFilter(field_name='academic_year__id')
    academic_year_name = django_filters.CharFilter(field_name='academic_year__name', lookup_expr='icontains')
    is_published = django_filters.BooleanFilter(field_name='is_published')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    start_date = django_filters.DateFilter(field_name='start_date')
    start_date_gte = django_filters.DateFilter(field_name='start_date', lookup_expr='gte')
    start_date_lte = django_filters.DateFilter(field_name='start_date', lookup_expr='lte')
    end_date = django_filters.DateFilter(field_name='end_date')
    end_date_gte = django_filters.DateFilter(field_name='end_date', lookup_expr='gte')
    end_date_lte = django_filters.DateFilter(field_name='end_date', lookup_expr='lte')
    
    class Meta:
        model = Exam
        fields = ['name', 'exam_type', 'academic_year', 'is_published', 'is_active', 'start_date', 'end_date']

class HomeworkSubmissionFilter(django_filters.FilterSet):
    homework = django_filters.NumberFilter(field_name='homework__id')
    homework_title = django_filters.CharFilter(field_name='homework__title', lookup_expr='icontains')
    student = django_filters.NumberFilter(field_name='student__id')
    student_name = django_filters.CharFilter(field_name='student__user__full_name', lookup_expr='icontains')
    # status = django_filters.ChoiceFilter(choices=HomeworkSubmission.STATUS_CHOICES)
    graded_by = django_filters.NumberFilter(field_name='graded_by__id')
    submitted_at = django_filters.DateFilter(field_name='submitted_at')
    submitted_at_gte = django_filters.DateFilter(field_name='submitted_at', lookup_expr='gte')
    submitted_at_lte = django_filters.DateFilter(field_name='submitted_at', lookup_expr='lte')
    graded_at = django_filters.DateFilter(field_name='graded_at')
    graded_at_gte = django_filters.DateFilter(field_name='graded_at', lookup_expr='gte')
    graded_at_lte = django_filters.DateFilter(field_name='graded_at', lookup_expr='lte')
    
    # Grade range filters
    grade_min = django_filters.NumberFilter(field_name='grade', lookup_expr='gte')
    grade_max = django_filters.NumberFilter(field_name='grade', lookup_expr='lte')
    
    class Meta:
        model = HomeworkSubmission
        fields = ['homework', 'student', 'status', 'graded_by', 'submitted_at', 'graded_at', 'grade']





# # Academic Years
# /api/academic-years/?name=2024&is_current=true
# /api/academic-years/?start_date_gte=2024-01-01&end_date_lte=2024-12-31

# # Sections
# /api/sections/?grade_level=1&is_active=true
# /api/sections/?capacity_min=20&capacity_max=30

# # Teacher Assignments
# /api/teacher-assignments/?teacher_name=john&is_active=true
# /api/teacher-assignments/?subject=math&academic_year=1

# # Exams
# /api/exams/?is_published=true&start_date_gte=2024-03-01
# /api/exams/?exam_type_name=final&is_active=true

# # Homework Submissions
# /api/homework-submissions/?status=submitted&submitted_at_gte=2024-03-01
# /api/homework-submissions/?grade_min=80&grade_max=100