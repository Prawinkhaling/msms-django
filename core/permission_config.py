# core/permission_config.py
ROLE_PERMISSIONS = {
    'system_admin': {
        'can_manage_system': True,
        'can_manage_all_schools': True,
        'can_create_schools': True,
        'can_view_reports': True,
    },
    'school_admin': {
        'can_manage_school': True,
        'can_manage_users': True,
        'can_view_financials': True,
        'can_generate_reports': True,
    },
    'principal': {
        'can_manage_academics': True,
        'can_view_staff_performance': True,
        'can_approve_requests': True,
    },
    'teacher': {
        'can_manage_classes': True,
        'can_create_homework': True,
        'can_grade_students': True,
        'can_view_student_info': True,
    },
    'staff': {
        'can_manage_operations': True,
        'can_view_assigned_data': True,
    },
    'student': {
        'can_view_own_info': True,
        'can_submit_homework': True,
        'can_view_grades': True,
    },
    'parent': {
        'can_view_child_info': True,
        'can_communicate_teachers': True,
        'can_view_grades': True,
    }
}