from django import forms
from .models import BusinessListing
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import StudentProfile

class business_submissionform(forms.ModelForm):  # Use PascalCase for class names
    class Meta:
        model = BusinessListing
        # EITHER use fields (recommended):
        fields = ['name', 'image', 'description', 'category', 'contact_email', 'phone', 'website', 'instagram', 'twitter']
        
        # OR use exclude (alternative):
        # exclude = ['is_approved', 'submitted_at']
        
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'category': forms.Select(attrs={'class': 'form-control'}),
        }
        


class UserRegisterForm(UserCreationForm):
    username=forms.CharField(widget=forms.TextInput(attrs={'class':'input'}))
    email = forms.EmailField(widget=forms.TextInput(attrs={'class': 'input'}))
    password1= forms.CharField(widget=forms.PasswordInput(attrs={'class': ' input'}))
    password2= forms.CharField(widget=forms.PasswordInput(attrs={'class':'input'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['business_name', 'business_description', 'phone_number', 'website',]
