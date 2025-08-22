from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('accounts/signup/teacher/', views.TeacherSignUpView.as_view(), name='teacher_signup'),
    path('accounts/signup/student/', views.StudentSignUpView.as_view(), name='student_signup'),
    path('accounts/login/', views.login_view, name='login'),
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('teacher/classes/', views.manage_classes, name='manage_classes'),
    path('teacher/classes/add/', views.add_class, name='add_class'),
    path('teacher/classes/edit/<int:class_id>/', views.edit_class, name='edit_class'),
    path('teacher/classes/delete/<int:class_id>/', views.delete_class, name='delete_class'),
]