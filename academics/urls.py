from django.urls import path
from . import views

urlpatterns = [
    # Academic Years
    path('academic-years/', views.AcademicYearListCreateAPIView.as_view(), name='academic-year-list-create'),
    path('academic-years/<int:pk>/', views.AcademicYearDetailAPIView.as_view(), name='academic-year-detail'),
    path('academic-years/<int:pk>/set-current/', views.AcademicYearSetCurrentAPIView.as_view(), name='academic-year-set-current'),
    
    # Grade Levels
    path('grade-levels/', views.GradeLevelListCreateAPIView.as_view(), name='grade-level-list-create'),
    path('grade-levels/<int:pk>/', views.GradeLevelDetailAPIView.as_view(), name='grade-level-detail'),
    
    # Sections
    path('sections/', views.SectionListCreateAPIView.as_view(), name='section-list-create'),
    path('sections/<int:pk>/', views.SectionDetailAPIView.as_view(), name='section-detail'),
    
    # Subjects
    path('subjects/', views.SubjectListCreateAPIView.as_view(), name='subject-list-create'),
    path('subjects/<int:pk>/', views.SubjectDetailAPIView.as_view(), name='subject-detail'),
    
    # Teacher Assignments
    path('teacher-assignments/', views.TeacherAssignmentListCreateAPIView.as_view(), name='teacher-assignment-list-create'),
    path('teacher-assignments/<int:pk>/', views.TeacherAssignmentDetailAPIView.as_view(), name='teacher-assignment-detail'),
    
    # Exam Types
    path('exam-types/', views.ExamTypeListCreateAPIView.as_view(), name='exam-type-list-create'),
    path('exam-types/<int:pk>/', views.ExamTypeDetailAPIView.as_view(), name='exam-type-detail'),
    
    # Exams
    path('exams/', views.ExamListCreateAPIView.as_view(), name='exam-list-create'),
    path('exams/<int:pk>/', views.ExamDetailAPIView.as_view(), name='exam-detail'),
    path('exams/<int:pk>/publish/', views.ExamPublishAPIView.as_view(), name='exam-publish'),
    
    # Exam Schedules
    # path('exam-schedules/', views.ExamScheduleListCreateAPIView.as_view(), name='exam-schedule-list-create'),
    # path('exam-schedules/<int:pk>/', views.ExamScheduleDetailAPIView.as_view(), name='exam-schedule-detail'),
    
    # Grades
    # path('grades/', views.GradeListCreateAPIView.as_view(), name='grade-list-create'),
    # path('grades/<int:pk>/', views.GradeDetailAPIView.as_view(), name='grade-detail'),
    
    # Timetables
    # path('timetables/', views.TimetableListCreateAPIView.as_view(), name='timetable-list-create'),
    # path('timetables/<int:pk>/', views.TimetableDetailAPIView.as_view(), name='timetable-detail'),
    
    # Timetable Entries
    # path('timetable-entries/', views.TimetableEntryListCreateAPIView.as_view(), name='timetable-entry-list-create'),
    # path('timetable-entries/<int:pk>/', views.TimetableEntryDetailAPIView.as_view(), name='timetable-entry-detail'),
    
    # # Syllabus
    # path('syllabus/', views.SyllabusListCreateAPIView.as_view(), name='syllabus-list-create'),
    # path('syllabus/<int:pk>/', views.SyllabusDetailAPIView.as_view(), name='syllabus-detail'),
    
    # Homeworks
    # path('homeworks/', views.HomeworkListCreateAPIView.as_view(), name='homework-list-create'),
    # path('homeworks/<int:pk>/', views.HomeworkDetailAPIView.as_view(), name='homework-detail'),
    # path('homeworks/<int:pk>/publish/', views.HomeworkPublishAPIView.as_view(), name='homework-publish'),
    # path('homeworks/<int:pk>/submissions/', views.HomeworkSubmissionsListAPIView.as_view(), name='homework-submissions'),
    
    # # Homework Submissions
    path('homework-submissions/', views.HomeworkSubmissionListCreateAPIView.as_view(), name='homework-submission-list-create'),
    path('homework-submissions/<int:pk>/', views.HomeworkSubmissionDetailAPIView.as_view(), name='homework-submission-detail'),
    path('homework-submissions/<int:pk>/submit/', views.HomeworkSubmissionSubmitAPIView.as_view(), name='homework-submission-submit'),
    path('homework-submissions/<int:pk>/grade/', views.HomeworkSubmissionGradeAPIView.as_view(), name='homework-submission-grade'),
    
    # Submission Attachments
    # path('submission-attachments/', views.SubmissionAttachmentListCreateAPIView.as_view(), name='submission-attachment-list-create'),
    # path('submission-attachments/<int:pk>/', views.SubmissionAttachmentDetailAPIView.as_view(), name='submission-attachment-detail'),
]