from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from .models import *
from .serializers import *
from .filters import *
from core.permissions import *

# Academic Years
class AcademicYearListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = AcademicYearSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = AcademicYearFilter
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.profile_schools.exists():
            # Get all schools associated with the user's profile
            user_schools = user.profile.profile_schools.filter(is_active=True)
            school_ids = user_schools.values_list('school_id', flat=True)
            
            return AcademicYear.objects.filter(school_id__in=school_ids)\
                .select_related('school')\
                .order_by('-start_date')
        return AcademicYear.objects.none()
    
    def perform_create(self, serializer):
        user = self.request.user
        if hasattr(user, 'profile'):
            # Get the first active school or handle multiple schools
            user_school = user.profile.profile_schools.filter(is_active=True).first()
            if user_school:
                serializer.save(school=user_school.school)
            else:
                raise serializers.ValidationError("User is not associated with any active school")

class AcademicYearDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AcademicYearSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def get_queryset(self):
        # user = self.request.user
        # if hasattr(user, 'profile') and user.profile.school:
        #     return AcademicYear.objects.filter(school=user.profile.school)
        # return AcademicYear.objects.none()
        return "False"

class AcademicYearSetCurrentAPIView(APIView):
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    # def post(self, request, pk):
        # try:
        #     academic_year = AcademicYear.objects.get(pk=pk, school=request.user.profile.school)
            
        #     # Set all academic years in the school to not current
        #     AcademicYear.objects.filter(school=academic_year.school).update(is_current=False)
            
        #     # Set this one as current
        #     academic_year.is_current = True
        #     academic_year.save()
            
        #     return Response({'status': 'Academic year set as current'})
        # except AcademicYear.DoesNotExist:
        #     return Response(
        #         {'error': 'Academic year not found'}, 
        #         status=status.HTTP_404_NOT_FOUND
        #     )

# Grade Levels
class GradeLevelListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = GradeLevelSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    filter_backends = [DjangoFilterBackend]
    filterset_class = GradeLevelFilter
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return GradeLevel.objects.filter(school=user.profile.school)\
                .select_related('school')\
                .prefetch_related('sections')\
                .order_by('order')
        return GradeLevel.objects.none()
    
    def perform_create(self, serializer):
        if hasattr(self.request.user, 'profile'):
            serializer.save(school=self.request.user.profile.school)

class GradeLevelDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = GradeLevelSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return GradeLevel.objects.filter(school=user.profile.school)
        return GradeLevel.objects.none()

# Sections
class SectionListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = SectionSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    filter_backends = [DjangoFilterBackend]
    filterset_class = SectionFilter
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return Section.objects.filter(grade_level__school=user.profile.school)\
                .select_related('grade_level', 'class_teacher', 'class_teacher__user')\
                .prefetch_related('student_set')\
                .order_by('grade_level__order', 'name')
        return Section.objects.none()

class SectionDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = SectionSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return Section.objects.filter(grade_level__school=user.profile.school)
        return Section.objects.none()

# Subjects
class SubjectListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = SubjectSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    filter_backends = [DjangoFilterBackend]
    filterset_class = SubjectFilter
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return Subject.objects.filter(school=user.profile.school)\
                .select_related('school')\
                .prefetch_related('teacherassignment_set')\
                .order_by('name')
        return Subject.objects.none()
    
    def perform_create(self, serializer):
        if hasattr(self.request.user, 'profile'):
            serializer.save(school=self.request.user.profile.school)

class SubjectDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = SubjectSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return Subject.objects.filter(school=user.profile.school)
        return Subject.objects.none()

# Teacher Assignments
class TeacherAssignmentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TeacherAssignmentSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    filter_backends = [DjangoFilterBackend]
    filterset_class = TeacherAssignmentFilter
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return TeacherAssignment.objects.filter(
                Q(teacher__school=user.profile.school) |
                Q(subject__school=user.profile.school) |
                Q(section__grade_level__school=user.profile.school)
            ).select_related(
                'teacher', 'teacher__user',
                'subject', 
                'section', 'section__grade_level',
                'academic_year'
            ).distinct()
        return TeacherAssignment.objects.none()

class TeacherAssignmentDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TeacherAssignmentSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return TeacherAssignment.objects.filter(
                Q(teacher__school=user.profile.school) |
                Q(subject__school=user.profile.school) |
                Q(section__grade_level__school=user.profile.school)
            ).distinct()
        return TeacherAssignment.objects.none()

# Exam Types
class ExamTypeListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ExamTypeSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    filter_backends = [DjangoFilterBackend]
    filterset_class = ExamTypeFilter
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return ExamType.objects.filter(school=user.profile.school)\
                .select_related('school')\
                .order_by('name')
        return ExamType.objects.none()
    
    def perform_create(self, serializer):
        if hasattr(self.request.user, 'profile'):
            serializer.save(school=self.request.user.profile.school)

class ExamTypeDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ExamTypeSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return ExamType.objects.filter(school=user.profile.school)
        return ExamType.objects.none()

# Exams
class ExamListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ExamSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    filter_backends = [DjangoFilterBackend]
    filterset_class = ExamFilter
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return Exam.objects.filter(
                academic_year__school=user.profile.school
            ).select_related(
                'exam_type', 'academic_year', 'created_by', 'created_by__user'
            ).prefetch_related('schedule').order_by('-start_date')
        return Exam.objects.none()
    
    def perform_create(self, serializer):
        if hasattr(self.request.user, 'profile'):
            serializer.save(created_by=self.request.user.profile)

class ExamDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ExamSerializer
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.school:
            return Exam.objects.filter(academic_year__school=user.profile.school)
        return Exam.objects.none()

class ExamPublishAPIView(APIView):
    permission_classes = [IsAuthenticated, IsSchoolStaff]
    
    def post(self, request, pk):
        try:
            exam = Exam.objects.get(pk=pk, academic_year__school=request.user.profile.school)
            exam.is_published = True
            exam.save()
            return Response({'status': 'Exam published successfully'})
        except Exam.DoesNotExist:
            return Response(
                {'error': 'Exam not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )

# Continue this pattern for all other models...
# (The remaining views follow the same pattern as above)

# Homework Submissions (showing a few more examples)
class HomeworkSubmissionListCreateAPIView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = HomeworkSubmissionFilter
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return HomeworkSubmissionCreateSerializer
        return HomeworkSubmissionSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = HomeworkSubmission.objects.select_related(
            'homework', 'student', 'student__user', 
            'graded_by', 'graded_by__user'
        ).prefetch_related('attachments')
        
        if hasattr(user, 'student'):
            queryset = queryset.filter(student=user.student)
        elif hasattr(user, 'teacher'):
            queryset = queryset.filter(homework__teacher=user.teacher)
        elif hasattr(user, 'profile') and user.profile.school:
            queryset = queryset.filter(homework__school=user.profile.school)
        else:
            queryset = HomeworkSubmission.objects.none()
        
        return queryset

class HomeworkSubmissionDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        return HomeworkSubmissionSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = HomeworkSubmission.objects.select_related(
            'homework', 'student', 'student__user'
        )
        
        if hasattr(user, 'student'):
            queryset = queryset.filter(student=user.student)
        elif hasattr(user, 'teacher'):
            queryset = queryset.filter(homework__teacher=user.teacher)
        elif hasattr(user, 'profile') and user.profile.school:
            queryset = queryset.filter(homework__school=user.profile.school)
        else:
            queryset = HomeworkSubmission.objects.none()
        
        return queryset

class HomeworkSubmissionSubmitAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudent]
    
    def post(self, request, pk):
        try:
            submission = HomeworkSubmission.objects.get(pk=pk, student=request.user.student)
            
            if submission.status in ['submitted', 'late', 'graded']:
                return Response(
                    {'error': 'Homework already submitted'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            submission.status = 'late' if timezone.now() > submission.homework.due_date else 'submitted'
            submission.submitted_at = timezone.now()
            submission.save()
            
            return Response({'status': 'Homework submitted successfully'})
            
        except HomeworkSubmission.DoesNotExist:
            return Response(
                {'error': 'Submission not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )

class HomeworkSubmissionGradeAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTeacher]
    
    def post(self, request, pk):
        try:
            submission = HomeworkSubmission.objects.get(
                pk=pk, 
                homework__teacher=request.user.teacher
            )
            
            grade = request.data.get('grade')
            feedback = request.data.get('feedback', '')
            
            if not grade:
                return Response(
                    {'error': 'Grade is required'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            submission.grade = grade
            submission.feedback = feedback
            submission.status = 'graded'
            submission.graded_by = request.user.teacher
            submission.graded_at = timezone.now()
            submission.save()
            
            return Response({'status': 'Homework graded successfully'})
            
        except HomeworkSubmission.DoesNotExist:
            return Response(
                {'error': 'Submission not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )