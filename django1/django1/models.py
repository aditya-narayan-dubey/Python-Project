#models.py file for create table sturcture in django
from django.db import models

class mstuser1(models.Model):
    name=models.CharField(max_length=30)
    mobile=models.BigIntegerField()
    emailid=models.CharField(max_length=50)
    pwd=models.CharField(max_length=15)
    role=models.CharField(max_length=15)
