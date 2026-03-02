from django.db import models
from django.contrib.auth.models import User


class Notes(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "notes"
        verbose_name_plural = "notes"


class Homework(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=50)
    title = models.CharField(max_length=200)
    description = models.TextField()
    due = models.DateTimeField()
    is_finished = models.BooleanField(default=False)

    def __str__(self):
        return self.title


from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Todo(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)

    due_date = models.DateField()
    completed = models.BooleanField(default=False)  # ✅ ONLY THIS
    created_at = models.DateTimeField(auto_now_add=True)

    def is_overdue(self):
        return not self.completed and self.due_date < timezone.now().date()

    def priority(self):
        days_left = (self.due_date - timezone.now().date()).days
        if days_left < 0:
            return "Overdue"
        elif days_left <= 1:
            return "High"
        elif days_left <= 3:
            return "Medium"
        else:
            return "Low"

    def __str__(self):
        return self.title




class VoiceNote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="voice_notes")
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.text[:30]}"


from django.db import models

class StudyRoom(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

from django.db import models
from django.contrib.auth.models import User

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    full_name = models.CharField(max_length=200, blank=True)
    roll_no = models.CharField(max_length=50, blank=True)
    branch = models.CharField(max_length=100, blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.full_name or self.user.username


