from django import forms
from django.utils import timezone

from .models import Employee


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            "first_name", "last_name", "email", "phone", "role",
            "department", "joining_date", "salary", "is_active",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs={"placeholder": "Jane"}),
            "last_name": forms.TextInput(attrs={"placeholder": "Doe"}),
            "email": forms.EmailInput(attrs={"placeholder": "jane@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+91 9876543210"}),
            "role": forms.TextInput(attrs={"placeholder": "Software Engineer"}),
            "department": forms.Select(),
            "joining_date": forms.DateInput(attrs={"type": "date"}),
            "salary": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "is_active": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["joining_date"].initial = timezone.localdate()

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        matches = Employee.objects.filter(email__iexact=email)
        if self.instance.pk:
            matches = matches.exclude(pk=self.instance.pk)
        if matches.exists():
            raise forms.ValidationError("An employee with this email already exists.")
        return email