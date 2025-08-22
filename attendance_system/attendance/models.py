from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # Add related_name to resolve clashes with the default User model
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='attendance_user_set',  # Unique related_name
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='attendance_user_permissions_set', # Unique related_name
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )
    is_student = models.BooleanField(default=False)
    is_teacher = models.BooleanField(default=False)

class StudentClass(models.Model):
    name = models.CharField(max_length=100) # e.g., "12th D"

    def __str__(self):
        return self.name

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    student_id = models.CharField(max_length=100)
    # Assign a student to a class permanently
    student_class = models.ForeignKey(StudentClass, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.user.username

class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    teacher_id = models.CharField(max_length=100)
    
    def __str__(self):
        return self.user.username

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    date = models.DateField()
    present = models.BooleanField(default=False)
    student_class = models.ForeignKey(StudentClass, on_delete=models.CASCADE)

class TeacherAttendance(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    date = models.DateField()
    login_time = models.DateTimeField()
    has_marked_attendance = models.BooleanField(default=False)

class AttendanceIssue(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField()
    issue = models.TextField()
    resolved = models.BooleanField(default=False)