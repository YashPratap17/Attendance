from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Student, Teacher, StudentClass, Attendance, TeacherAttendance, AttendanceIssue

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_student', 'is_teacher')
    list_filter = ('is_student', 'is_teacher', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('User Type', {'fields': ('is_student', 'is_teacher')}),
    )

admin.site.register(User, CustomUserAdmin)
admin.site.register(Student)
admin.site.register(Teacher)
admin.site.register(StudentClass)
admin.site.register(Attendance)
admin.site.register(TeacherAttendance)
admin.site.register(AttendanceIssue)