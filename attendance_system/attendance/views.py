from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.generic import CreateView
from django.utils import timezone
from datetime import date

from .forms import TeacherSignUpForm, StudentSignUpForm
from .models import User, TeacherAttendance, StudentClass, Student, Attendance, AttendanceIssue, Teacher

def is_teacher(user):
    return user.is_authenticated and hasattr(user, 'teacher')

def is_student(user):
    return user.is_authenticated and hasattr(user, 'student')

def home(request):
    return render(request, 'attendance/home.html')

class TeacherSignUpView(CreateView):
    model = User
    form_class = TeacherSignUpForm
    template_name = 'registration/signup_form.html'
    success_url = '/teacher/dashboard/'

    def get_context_data(self, **kwargs):
        kwargs['user_type'] = 'teacher'
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(self.success_url)

class StudentSignUpView(CreateView):
    model = User
    form_class = StudentSignUpForm
    template_name = 'registration/signup_form.html'
    success_url = '/student/dashboard/'

    def get_context_data(self, **kwargs):
        kwargs['user_type'] = 'student'
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(self.success_url)

def login_view(request):
    # If user is already authenticated, redirect them
    if request.user.is_authenticated:
        if hasattr(request.user, 'teacher'):
            return redirect('teacher_dashboard')
        elif hasattr(request.user, 'student'):
            return redirect('student_dashboard')
        else:
            return redirect('/admin')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if hasattr(user, 'teacher'):
                    TeacherAttendance.objects.update_or_create(
                        teacher=user.teacher,
                        date=date.today(),
                        defaults={'login_time': timezone.now()}
                    )
                    return redirect('teacher_dashboard')
                elif hasattr(user, 'student'):
                    return redirect('student_dashboard')
                else:
                    return redirect('/admin')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'registration/login.html', {'form': form})

@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    teacher = request.user.teacher
    today = date.today()
    teacher_attendance, created = TeacherAttendance.objects.get_or_create(
        teacher=teacher, 
        date=today,
        defaults={'login_time': timezone.now()}
    )
    classes = StudentClass.objects.all()
    
    students = None
    selected_class_id = request.GET.get('student_class')

    if request.method == 'POST':
        class_id = request.POST.get('student_class')
        selected_class = StudentClass.objects.get(id=class_id)
        students_in_class = Student.objects.filter(student_class=selected_class)
        
        for student in students_in_class:
            is_present = request.POST.get(f'student_{student.user.id}') == 'on'
            Attendance.objects.update_or_create(
                student=student,
                teacher=teacher,
                date=today,
                student_class=selected_class,
                defaults={'present': is_present}
            )
        
        teacher_attendance.has_marked_attendance = True
        teacher_attendance.save()
        messages.success(request, 'Attendance marked successfully!')
        return redirect('teacher_dashboard')

    if selected_class_id:
        students = Student.objects.filter(student_class_id=selected_class_id)

    context = {
        'teacher_attendance': teacher_attendance,
        'classes': classes,
        'students': students,
        'selected_class_id': selected_class_id,
    }
    return render(request, 'attendance/teacher_dashboard.html', context)

@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    student = request.user.student
    attendances = Attendance.objects.filter(student=student).order_by('-date')
    total_days = attendances.count()
    present_days = attendances.filter(present=True).count()
    percentage = (present_days / total_days * 100) if total_days > 0 else 0

    if request.method == 'POST':
        issue_text = request.POST.get('issue')
        AttendanceIssue.objects.create(
            student=student,
            date=date.today(),
            issue=issue_text
        )
        messages.success(request, 'Issue submitted successfully!')
        return redirect('student_dashboard')

    context = {
        'attendances': attendances,
        'percentage': round(percentage, 2)
    }
    return render(request, 'attendance/student_dashboard.html', context)

@login_required
@user_passes_test(is_teacher)
def manage_classes(request):
    classes = StudentClass.objects.all()
    return render(request, 'attendance/manage_classes.html', {'classes': classes})

@login_required
@user_passes_test(is_teacher)
def add_class(request):
    if request.method == 'POST':
        class_name = request.POST.get('class_name')
        if class_name:
            StudentClass.objects.create(name=class_name)
            messages.success(request, f'Class "{class_name}" created successfully.')
            return redirect('manage_classes')
    
    return render(request, 'attendance/add_class.html')

@login_required
@user_passes_test(is_teacher)
def edit_class(request, class_id):
    class_obj = get_object_or_404(StudentClass, id=class_id)
    
    if request.method == 'POST':
        class_name = request.POST.get('class_name')
        if class_name:
            class_obj.name = class_name
            class_obj.save()
            messages.success(request, f'Class updated to "{class_name}" successfully.')
            return redirect('manage_classes')
    
    return render(request, 'attendance/edit_class.html', {'class_obj': class_obj})

@login_required
@user_passes_test(is_teacher)
def delete_class(request, class_id):
    class_obj = get_object_or_404(StudentClass, id=class_id)
    
    if request.method == 'POST':
        class_name = class_obj.name
        class_obj.delete()
        messages.success(request, f'Class "{class_name}" deleted successfully.')
        return redirect('manage_classes')
    
    return render(request, 'attendance/delete_class.html', {'class_obj': class_obj})