from rest_framework import serializers
from .models import Student

class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ["id", "user", "full_name", "roll_no", "branch", "year"]
        read_only_fields = ["id"]
