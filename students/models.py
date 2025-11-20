# students/models.py
from django.db import models
from django.contrib.auth.models import User
from core.models import Profile, UserSchool, School

class Student(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    admin_user = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name='student_profile')
    user_school = models.ForeignKey(UserSchool, on_delete=models.CASCADE, related_name='student_profiles')
    admission_number = models.CharField(max_length=50, unique=True)
    admission_date = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    blood_group = models.CharField(max_length=5, blank=True)
    medical_conditions = models.TextField(blank=True)
    emergency_contact = models.JSONField(default=dict)
    previous_school = models.TextField(blank=True)
    
    class Meta:
        db_table = 'students'

    def __str__(self):
        return self.admin_user.user.username

class Parent(models.Model):
    admin_user = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name='parent_profile')
    user_school = models.ForeignKey(UserSchool, on_delete=models.CASCADE, related_name='parent_profiles')
    occupation = models.CharField(max_length=100, blank=True)
    annual_income = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    education = models.CharField(max_length=100, blank=True)
    
    class Meta:
        db_table = 'parents'

    def __str__(self):
        return self.admin_user.user.username

class ParentStudent(models.Model):
    parent = models.ForeignKey(Parent, on_delete=models.CASCADE, related_name='children')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='parents')
    relationship = models.CharField(max_length=50)
    is_primary = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'parent_students'
        unique_together = ['parent', 'student']

class StudentEnrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    section = models.ForeignKey('academics.Section', on_delete=models.CASCADE, related_name='enrollments')
    academic_year = models.ForeignKey('academics.AcademicYear', on_delete=models.CASCADE)
    roll_number = models.IntegerField()
    enrollment_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'student_enrollments'
        unique_together = ['section', 'academic_year', 'roll_number']
    
    def __str__(self):
        return self.student.admin_user.user.first_name +" "+self.student.admin_user.user.first_name+"("+self.roll_number+")"

class StudentAttendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('half_day', 'Half Day'),
    ]
    
    enrollment = models.ForeignKey(StudentEnrollment, on_delete=models.CASCADE, related_name='attendance')
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)
    recorded_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'student_attendance'
        unique_together = ['enrollment', 'date']

class StudentGrade(models.Model):
    enrollment = models.ForeignKey(StudentEnrollment, on_delete=models.CASCADE, related_name='grades')
    exam_schedule = models.ForeignKey('academics.ExamSchedule', on_delete=models.CASCADE)
    marks_obtained = models.DecimalField(max_digits=6, decimal_places=2)
    max_marks = models.DecimalField(max_digits=6, decimal_places=2, default=100)
    grade = models.ForeignKey('academics.Grade', on_delete=models.SET_NULL, null=True)
    remarks = models.TextField(blank=True)
    
    class Meta:
        db_table = 'student_grades'
        unique_together = ['enrollment', 'exam_schedule']
    

    def __str__(self):
        return self.grade.name

class StudentFee(models.Model):
    enrollment = models.ForeignKey(StudentEnrollment, on_delete=models.CASCADE, related_name='fees')
    fee_structure = models.ForeignKey('operations.FeeStructure', on_delete=models.CASCADE)
    academic_year = models.ForeignKey('academics.AcademicYear', on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('partial', 'Partial'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
    ])
    
    class Meta:
        db_table = 'student_fees'

class Alumni(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name='alumni_record')
    graduation_year = models.ForeignKey('academics.AcademicYear', on_delete=models.CASCADE)
    current_occupation = models.CharField(max_length=100, blank=True)
    higher_education = models.TextField(blank=True)
    contact_email = models.EmailField(blank=True)
    linkedin_profile = models.URLField(blank=True)
    is_active_member = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'alumni'