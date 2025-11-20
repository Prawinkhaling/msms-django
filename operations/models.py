# operations/models.py
from django.db import models
from django.contrib.auth.models import User
from core.models import School, Profile, UserSchool

class FeeStructure(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='fee_structures')
    grade_level = models.ForeignKey('academics.GradeLevel', on_delete=models.CASCADE)
    academic_year = models.ForeignKey('academics.AcademicYear', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'fee_structures'
        unique_together = ['grade_level', 'academic_year']

class FeeItem(models.Model):
    FEE_TYPES = [
        ('tuition', 'Tuition Fee'),
        ('transport', 'Transport Fee'),
        ('hostel', 'Hostel Fee'),
        ('lab', 'Lab Fee'),
        ('sports', 'Sports Fee'),
        ('library', 'Library Fee'),
        ('other', 'Other'),
    ]
    
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE, related_name='fee_items')
    name = models.CharField(max_length=100)
    fee_type = models.CharField(max_length=20, choices=FEE_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_optional = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'fee_items'

class FeeTransaction(models.Model):
    student_fee = models.ForeignKey('students.StudentFee', on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50, choices=[
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('online', 'Online'),
        ('cheque', 'Cheque'),
    ])
    transaction_id = models.CharField(max_length=100, blank=True)
    receipt_number = models.CharField(max_length=100, unique=True)
    recorded_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'fee_transactions'

class Book(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='books')
    isbn = models.CharField(max_length=20, blank=True)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    publisher = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=100)
    total_copies = models.IntegerField(default=1)
    available_copies = models.IntegerField(default=1)
    location = models.CharField(max_length=100, blank=True)
    added_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'books'

class BookIssue(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='issues')
    user_school = models.ForeignKey(UserSchool, on_delete=models.CASCADE)
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=[
        ('issued', 'Issued'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
    ])
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    issued_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'book_issues'

class Asset(models.Model):
    ASSET_TYPES = [
        ('furniture', 'Furniture'),
        ('equipment', 'Equipment'),
        ('electronic', 'Electronic'),
        ('stationery', 'Stationery'),
        ('other', 'Other'),
    ]
    
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='assets')
    name = models.CharField(max_length=200)
    asset_type = models.CharField(max_length=20, choices=ASSET_TYPES)
    serial_number = models.CharField(max_length=100, blank=True)
    purchase_date = models.DateField(blank=True, null=True)
    purchase_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('maintenance', 'Under Maintenance'),
        ('disposed', 'Disposed'),
    ])
    added_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'assets'

class TransportRoute(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='transport_routes')
    name = models.CharField(max_length=100)
    route_details = models.TextField()
    driver_name = models.CharField(max_length=100)
    driver_contact = models.CharField(max_length=20)
    vehicle_number = models.CharField(max_length=20)
    capacity = models.IntegerField()
    created_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'transport_routes'

class TransportAllocation(models.Model):
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='transport_allocation')
    route = models.ForeignKey(TransportRoute, on_delete=models.CASCADE)
    pickup_point = models.CharField(max_length=200)
    pickup_time = models.TimeField()
    dropoff_time = models.TimeField()
    monthly_fee = models.DecimalField(max_digits=8, decimal_places=2)
    allocated_by = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'transport_allocations'

class Announcement(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=200)
    content = models.TextField()
    target_audience = models.JSONField(default=dict)
    publish_date = models.DateTimeField()
    expiry_date = models.DateTimeField(blank=True, null=True)
    is_urgent = models.BooleanField(default=False)
    created_by = models.ForeignKey(Profile, on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'announcements'

class Message(models.Model):
    sender = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='sent_messages')
    recipients = models.ManyToManyField(Profile, related_name='received_messages')
    subject = models.CharField(max_length=200)
    content = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'messages'