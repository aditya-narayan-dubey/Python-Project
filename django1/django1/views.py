#write your program logics here 
from django.shortcuts import render
#for call models 
from . import models

def home(request):
    return render(request,"masterpage.html")

def about(request):
    return render(request,"about.html")

def register(request):
    if request.method=="GET":
        return render(request,"register.html")
    else: #post method
        name=request.POST.get("name")
        mobile=request.POST.get("mobile")
        email=request.POST.get("email")
        pwd=request.POST.get("pwd")
        res=models.mstuser1(name=name,mobile=mobile,email=email,pwd=pwd)
        res.save()
    return render(request,"register.html")

def contact(request):
    return render(request,"contact.html")

def login(request):
    return render(request,"login.html")