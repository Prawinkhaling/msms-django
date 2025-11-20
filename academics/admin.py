from django.contrib import admin
from .models import *


admin.site.register([AcademicYear, GradeLevel, Section, Subject, TeacherAssignment, ExamType, Exam,ExamSchedule,Grade,Timetable,TimetableEntry,Syllabus,Homework,HomeworkSubmission,SubmissionAttachment])
