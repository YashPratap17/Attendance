from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Student, Teacher, StudentClass

class TeacherSignUpForm(UserCreationForm):
    teacher_id = forms.CharField(max_length=100, required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'teacher_id')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data.get('first_name')
        user.last_name = self.cleaned_data.get('last_name')
        user.email = self.cleaned_data.get('email')
        user.is_teacher = True
        if commit:
            user.save()
            Teacher.objects.create(
                user=user, 
                teacher_id=self.cleaned_data.get('teacher_id')
            )
        return user

class StudentSignUpForm(UserCreationForm):
    student_id = forms.CharField(max_length=100, required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)
    student_class = forms.ModelChoiceField(
        queryset=StudentClass.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text="Select your class."
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'student_id', 'student_class')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data.get('first_name')
        user.last_name = self.cleaned_data.get('last_name')
        user.email = self.cleaned_data.get('email')
        user.is_student = True
        if commit:
            user.save()
            Student.objects.create(
                user=user, 
                student_id=self.cleaned_data.get('student_id'),
                student_class=self.cleaned_data.get('student_class')
            )
        return user