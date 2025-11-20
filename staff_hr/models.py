# staff_hr/models.py
from django.db import models
from django.contrib.auth.models import User
from core.models import Profile, UserSchool, School

class Staff(models.Model):
    EMPLOYMENT_TYPE = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
    ]
    
    admin_user = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name='staff_profile')
    user_school = models.ForeignKey(UserSchool, on_delete=models.CASCADE, related_name='staff_profiles')
    employee_id = models.CharField(max_length=50, unique=True)
    joining_date = models.DateField()
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPE)
    designation = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    qualifications = models.JSONField(default=list)
    experience_years = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'staff'

class Teacher(models.Model):
    staff = models.OneToOneField(Staff, on_delete=models.CASCADE, related_name='teacher_profile')
    subjects = models.ManyToManyField('academics.Subject', related_name='teachers')
    max_teaching_hours = models.IntegerField(default=40)
    is_class_teacher = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'teachers'

class StaffAttendance(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='attendance')
    date = models.DateField()
    check_in = models.DateTimeField(blank=True, null=True)
    check_out = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=[
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('half_day', 'Half Day'),
    ])
    working_hours = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    
    class Meta:
        db_table = 'staff_attendance'
        unique_together = ['staff', 'date']

class LeaveType(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='leave_types')
    name = models.CharField(max_length=100)
    max_days_per_year = models.IntegerField()
    carry_forward = models.BooleanField(default=False)
    requires_approval = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'leave_types'

class LeaveApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]
    
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='leave_applications')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True)
    applied_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'leave_applications'

class Payroll(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='payrolls')
    month = models.DateField()
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    allowances = models.JSONField(default=dict)
    deductions = models.JSONField(default=dict)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('processed', 'Processed'),
        ('paid', 'Paid'),
    ])
    
    class Meta:
        db_table = 'payroll'
        unique_together = ['staff', 'month']

class PerformanceReview(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='performance_reviews')
    review_period = models.CharField(max_length=50)
    reviewer = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='conducted_reviews')
    rating = models.DecimalField(max_digits=3, decimal_places=1)
    strengths = models.TextField()
    improvement_areas = models.TextField()
    goals = models.JSONField(default=list)
    review_date = models.DateField(auto_now_add=True)
    
    class Meta:
        db_table = 'performance_reviews'