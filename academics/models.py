# academics/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User
from core.models import School, Profile

class AcademicYear(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='academic_years')
    name = models.CharField(max_length=50)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'academic_years'
        unique_together = ['school', 'name']

    def __str__(self):
        return self.name

class GradeLevel(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='grade_levels')
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=20)
    order = models.IntegerField()
    description = models.TextField(blank=True)
    
    class Meta:
        db_table = 'grade_levels'
        unique_together = ['school', 'code']
        ordering = ['order']

class Section(models.Model):
    grade_level = models.ForeignKey(GradeLevel, on_delete=models.CASCADE, related_name='sections')
    name = models.CharField(max_length=50)
    capacity = models.IntegerField()
    room_number = models.CharField(max_length=20, blank=True)
    class_teacher = models.ForeignKey('staff_hr.Teacher', on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        db_table = 'sections'
        unique_together = ['grade_level', 'name']

class Subject(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    is_elective = models.BooleanField(default=False)
    credit_hours = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    
    class Meta:
        db_table = 'subjects'
        unique_together = ['school', 'code']

class TeacherAssignment(models.Model):
    teacher = models.ForeignKey('staff_hr.Teacher', on_delete=models.CASCADE, related_name='assignments')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'teacher_assignments'
        unique_together = ['subject', 'section', 'academic_year']

class ExamType(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='exam_types')
    name = models.CharField(max_length=100)
    weightage = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    class Meta:
        db_table = 'exam_types'
        unique_together = ['school', 'name']

class Exam(models.Model):
    exam_type = models.ForeignKey(ExamType, on_delete=models.CASCADE, related_name='exams')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'exams'

class ExamSchedule(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='schedule')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    exam_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    venue = models.CharField(max_length=100)
    
    class Meta:
        db_table = 'exam_schedule'

class Grade(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='grades')
    name = models.CharField(max_length=10)
    min_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    max_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    grade_point = models.DecimalField(max_digits=3, decimal_places=2)
    
    class Meta:
        db_table = 'grades'
        unique_together = ['school', 'name']

class Timetable(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='timetable')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'timetables'
        unique_together = ['section', 'academic_year']

class TimetableEntry(models.Model):
    DAY_CHOICES = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='entries')
    day = models.IntegerField(choices=DAY_CHOICES)
    period_number = models.IntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey('staff_hr.Teacher', on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'timetable_entries'
        ordering = ['day', 'period_number']

class Syllabus(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='syllabus')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    file = models.FileField(upload_to='syllabus/', blank=True, null=True)
    created_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'syllabus'
        unique_together = ['subject', 'academic_year']



# academics/models.py - ADD these models#############

class Homework(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('cancelled', 'Cancelled'),
    ]
    
    school = models.ForeignKey('core.School', on_delete=models.CASCADE, related_name='homeworks')
    teacher = models.ForeignKey('staff_hr.Teacher', on_delete=models.CASCADE, related_name='assigned_homeworks')
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='homeworks')
    title = models.CharField(max_length=200)
    instructions = models.TextField(blank=True)
    due_date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Many-to-many relationships
    sections = models.ManyToManyField('academics.Section', related_name='homeworks')
    attachment = models.FileField(upload_to='homeworks/attachments/%Y/%m/', blank=True, null=True)
    
    class Meta:
        db_table = 'homeworks'
        indexes = [
            models.Index(fields=['school', 'due_date']),
            models.Index(fields=['teacher', 'status']),
            models.Index(fields=['subject', 'due_date']),
        ]
        ordering = ['-due_date']

class HomeworkSubmission(models.Model):
    SUBMISSION_STATUS = [
        ('not_submitted', 'Not Submitted'),
        ('submitted', 'Submitted'),
        ('late', 'Late'),
        ('graded', 'Graded'),
    ]
    
    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='homework_submissions')
    status = models.CharField(max_length=20, choices=SUBMISSION_STATUS, default='not_submitted')
    submitted_at = models.DateTimeField(blank=True, null=True)
    grade = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    feedback = models.TextField(blank=True)
    feedback_image = models.ImageField(upload_to='homeworks/feedback/%Y/%m/', blank=True, null=True)
    graded_by = models.ForeignKey('staff_hr.Teacher', on_delete=models.SET_NULL, null=True, blank=True)
    graded_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'homework_submissions'
        unique_together = ['homework', 'student']
        indexes = [
            models.Index(fields=['homework', 'status']),
            models.Index(fields=['student', 'status']),
        ]

class SubmissionAttachment(models.Model):
    ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'webp', 'pdf', 'doc', 'docx']
    
    submission = models.ForeignKey(HomeworkSubmission, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='homeworks/submissions/%Y/%m/')
    file_name = models.CharField(max_length=255)
    file_size = models.PositiveIntegerField()
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'submission_attachments'