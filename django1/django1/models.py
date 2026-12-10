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

    #python manage.py makemigrations
    #python manage.py migrate