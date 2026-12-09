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
     emailid=request.POST.get("emailid") 
     pwd=request.POST.get("pwd") 
     res=models.mstuser1(name=name,mobile=mobile,
                         emailid=emailid,pwd=pwd,
                         role="student")     
     res.save()
     return render(request,"register.html")

def contact(request):
    return render(request,"contact.html")

def login(request):
    if(request.method=="GET"):
     return render(request,"login.html",{"msg":""})
    else:
     emailid=request.POST.get("emailid")
     pwd=request.POST.get("pwd")
     res=models.mstuser1.objects.filter(emailid=emailid,pwd=pwd)
     if(len(res)>0):
        msg="login success"
     else:
       msg="Invalid emailid and password"    
     return render(request,"login.html",{"msg":msg})  
       