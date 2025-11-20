from rest_framework import serializers
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import *

class AcademicYearSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = AcademicYear
        fields = '__all__'
        read_only_fields = ('id',)

class GradeLevelSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    section_count = serializers.SerializerMethodField()
    
    class Meta:
        model = GradeLevel
        fields = '__all__'
        read_only_fields = ('id',)
    
    def get_section_count(self, obj):
        return obj.sections.count()

class SectionSerializer(serializers.ModelSerializer):
    grade_level_name = serializers.CharField(source='grade_level.name', read_only=True)
    class_teacher_name = serializers.SerializerMethodField()
    current_student_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Section
        fields = '__all__'
        read_only_fields = ('id',)
    
    def get_class_teacher_name(self, obj):
        if obj.class_teacher:
            return obj.class_teacher.user.get_full_name()
        return None
    
    def get_current_student_count(self, obj):
        # Assuming you have a Student model with section field
        return obj.student_set.count() if hasattr(obj, 'student_set') else 0

class SubjectSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    teacher_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Subject
        fields = '__all__'
        read_only_fields = ('id',)
    
    def get_teacher_count(self, obj):
        return obj.teacherassignment_set.count()

class TeacherAssignmentSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.user.get_full_name', read_only=True)
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    section_name = serializers.CharField(source='section.name', read_only=True)
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    
    class Meta:
        model = TeacherAssignment
        fields = '__all__'
        read_only_fields = ('id',)

class ExamTypeSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = ExamType
        fields = '__all__'
        read_only_fields = ('id',)

class ExamSerializer(serializers.ModelSerializer):
    exam_type_name = serializers.CharField(source='exam_type.name', read_only=True)
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.user.get_full_name', read_only=True)
    
    class Meta:
        model = Exam
        fields = '__all__'
        read_only_fields = ('id', 'created_by')

class ExamScheduleSerializer(serializers.ModelSerializer):
    exam_name = serializers.CharField(source='exam.name', read_only=True)
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    section_name = serializers.CharField(source='section.name', read_only=True)
    grade_level_name = serializers.CharField(source='section.grade_level.name', read_only=True)
    
    class Meta:
        model = ExamSchedule
        fields = '__all__'
        read_only_fields = ('id',)

class GradeSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = Grade
        fields = '__all__'
        read_only_fields = ('id',)

class TimetableSerializer(serializers.ModelSerializer):
    section_name = serializers.CharField(source='section.name', read_only=True)
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.user.get_full_name', read_only=True)
    entry_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Timetable
        fields = '__all__'
        read_only_fields = ('id', 'created_by')
    
    def get_entry_count(self, obj):
        return obj.entries.count()

class TimetableEntrySerializer(serializers.ModelSerializer):
    timetable_name = serializers.CharField(source='timetable.section.name', read_only=True)
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.user.get_full_name', read_only=True)
    day_display = serializers.CharField(source='get_day_display', read_only=True)
    
    class Meta:
        model = TimetableEntry
        fields = '__all__'
        read_only_fields = ('id',)

class SyllabusSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    academic_year_name = serializers.CharField(source='academic_year.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.user.get_full_name', read_only=True)
    file_url = serializers.FileField(source='file', read_only=True)
    
    class Meta:
        model = Syllabus
        fields = '__all__'
        read_only_fields = ('id', 'created_by', 'created_date')

class HomeworkSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.user.get_full_name', read_only=True)
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)
    section_names = serializers.SerializerMethodField()
    submission_stats = serializers.SerializerMethodField()
    attachment_url = serializers.FileField(source='attachment', read_only=True)
    
    class Meta:
        model = Homework
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_section_names(self, obj):
        return [section.name for section in obj.sections.all()]
    
    def get_submission_stats(self, obj):
        submissions = obj.submissions.all()
        total = submissions.count()
        submitted = submissions.filter(status__in=['submitted', 'late', 'graded']).count()
        graded = submissions.filter(status='graded').count()
        return {
            'total': total,
            'submitted': submitted,
            'graded': graded,
            'pending': total - submitted
        }
    
    def create(self, validated_data):
        sections_data = validated_data.pop('sections', [])
        homework = Homework.objects.create(**validated_data)
        homework.sections.set(sections_data)
        return homework
    
    def update(self, instance, validated_data):
        sections_data = validated_data.pop('sections', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if sections_data is not None:
            instance.sections.set(sections_data)
        
        return instance

class SubmissionAttachmentSerializer(serializers.ModelSerializer):
    file_url = serializers.FileField(source='file', read_only=True)
    
    class Meta:
        model = SubmissionAttachment
        fields = '__all__'
        read_only_fields = ('id', 'uploaded_at', 'file_name', 'file_size')

class HomeworkSubmissionSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    homework_title = serializers.CharField(source='homework.title', read_only=True)
    graded_by_name = serializers.CharField(source='graded_by.user.get_full_name', read_only=True)
    attachments = SubmissionAttachmentSerializer(many=True, read_only=True)
    feedback_image_url = serializers.ImageField(source='feedback_image', read_only=True)
    
    class Meta:
        model = HomeworkSubmission
        fields = '__all__'
        read_only_fields = ('id', 'submitted_at', 'graded_at')
    
    def validate(self, data):
        if self.instance and self.instance.status == 'graded':
            raise ValidationError("Cannot modify a graded submission.")
        return data

class HomeworkSubmissionCreateSerializer(serializers.ModelSerializer):
    attachments = serializers.ListField(
        child=serializers.FileField(max_length=100000, allow_empty_file=False),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = HomeworkSubmission
        fields = ['homework', 'student', 'attachments']
    
    @transaction.atomic
    def create(self, validated_data):
        attachments_data = validated_data.pop('attachments', [])
        submission = HomeworkSubmission.objects.create(**validated_data)
        
        for attachment_file in attachments_data:
            SubmissionAttachment.objects.create(
                submission=submission,
                file=attachment_file,
                file_name=attachment_file.name,
                file_size=attachment_file.size
            )
        
        return submission