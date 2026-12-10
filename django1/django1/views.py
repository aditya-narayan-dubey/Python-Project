
from django.shortcuts import render, redirect
from . import models
from django.contrib.auth import logout


def home(request):
    return render(request, "masterpage.html")


def about(request):
    return render(request, "about.html")


def register(request):
    if request.method == "GET":
        return render(request, "register.html")
    else:
        name = request.POST.get("name")
        mobile = request.POST.get("mobile")
        emailid = request.POST.get("emailid")
        pwd = request.POST.get("pwd")

        res = models.mstuser1(
            name=name,
            mobile=mobile,
            emailid=emailid,
            pwd=pwd,
            role="student"
        )

        res.save()
        return render(request, "register.html")


def contact(request):
    return render(request, "contact.html")


def login(request):
    if request.method == "GET":
        return render(request, "login.html", {"msg": ""})
    else:
        emailid = request.POST.get("emailid")
        pwd = request.POST.get("pwd")

        res = models.mstuser1.objects.filter(
            emailid=emailid, pwd=pwd
        )

        if len(res) > 0:
            msg = "Login success"

            role = res[0].role
            name = res[0].name

            request.session["role"] = role
            request.session["emailid"] = emailid
            request.session["name"] = name

            if role == "admin":
                return redirect("/adminhome/")
            elif role == "student":
                return redirect("/studenthome/")
            else:
                return redirect("/")

        else:
            msg = "Invalid emailid and password"

        return render(request, "login.html", {"msg": msg})


def adminhome(request):
    emailid = request.session.get("emailid")
    role = request.session.get("role")
    name = request.session.get("name")

    if role != "admin":
        return redirect("/login/")

    return render(request, "adminhome.html", {
        "role": role,
        "emailid": emailid,
        "name": name
    })


def logout1(request):
    logout(request)
    return redirect("/")


def studentlist(request):
    role = request.session.get("role")

    if role != "admin":
        return redirect("/login/")

    result = models.mstuser1.objects.filter(role="student")

    return render(request, "studentslist.html", {
        "result": result
    })


def studenthome(request):
    emailid = request.session.get("emailid")
    role = request.session.get("role")
    name = request.session.get("name")

    if role != "student":
        return redirect("/login/")

    return render(request, "studenthome.html", {
        "role": role,
        "emailid": emailid,
        "name": name
    })
