# core/validators.py
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta

class PasswordValidator:
    def validate(self, password, user=None):
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters long.")
        
        # Add more validation rules as needed
    
    def get_help_text(self):
        return "Password must be at least 8 characters long."

class PasswordHistoryValidator:
    def validate(self, password, user=None):
        if user:
            # Check against recent password history
            from .models import PasswordHistory
            recent_passwords = PasswordHistory.objects.filter(
                user=user,
                created_at__gte=timezone.now() - timedelta(days=90)
            )[:5]  # Last 5 passwords
            
            for old_password in recent_passwords:
                if old_password.check_password(password):
                    raise ValidationError("Cannot reuse recent passwords.")