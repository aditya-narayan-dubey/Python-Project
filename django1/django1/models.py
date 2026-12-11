from django.db import models


class mstuser1(models.Model):
    name = models.CharField(max_length=30)
    mobile = models.BigIntegerField()
    emailid = models.CharField(max_length=50)
    pwd = models.CharField(max_length=15)
    role = models.CharField(max_length=15)


class assignment(models.Model):
    assignmentno = models.AutoField(primary_key=True)
    assigntitle = models.CharField(max_length=25)
    submitdate = models.DateField()
    emailid = models.CharField(max_length=50)
    filename = models.CharField(max_length=50)
    status1 = models.CharField(max_length=15)

class solution(models.Model):
    solutionno = models.AutoField(primary_key=True)

    assignment = models.OneToOneField(
        assignment,
        on_delete=models.CASCADE
    )

    emailid = models.CharField(max_length=50)
    solutiontext = models.TextField(blank=True)

    filename = models.FileField(
        upload_to="solutions/",
        blank=True
    )

    submitdate = models.DateField(auto_now_add=True)
    status1 = models.CharField(max_length=15, default="pending")

    #python manage.py makemigrations
    #python manage.py migrate