from .emailAPI import sendMail
import smtplib
import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.db import transaction
from django.contrib.auth import logout
from django.core.files.storage import FileSystemStorage
from django.core.exceptions import SuspiciousFileOperation, ValidationError
from django.core.validators import validate_email
from django.http import FileResponse, Http404
from django.conf import settings
from . import models

import datetime
import os

logger = logging.getLogger(__name__)


def home(request):
    return render(request, "masterpage.html")


def about(request):
    return render(request, "about.html")


# Student Registration with Duplicate Email Check

def register(request):

    if request.method == "GET":
        return render(request, "register.html", {"msg": ""})

    else:

        name = request.POST.get("name")
        mobile = request.POST.get("mobile")
        emailid = request.POST.get("emailid", "").strip().lower()
        pwd = request.POST.get("pwd")

        # Email Validation

        try:

            validate_email(emailid)

            if len(emailid) > 50:
                raise ValidationError("Email is too long")

        except ValidationError:

            return render(request, "register.html", {
                "msg": "Please enter a valid email address!",
                "msg_type": "danger"
            })

        # Duplicate Email Check

        if models.mstuser1.objects.filter(
            emailid__iexact=emailid
        ).exists():

            return render(request, "register.html", {
                "msg": "Email already registered!",
                "msg_type": "danger"
            })

        # Save Student Information

        res = models.mstuser1(
            name=name,
            mobile=mobile,
            emailid=emailid,
            pwd=pwd,
            role="student"
        )

        res.save()

        # Send Registration Email

        try:

            sendMail(emailid, name)

            msg = "Registration successful! Confirmation email sent."

        except (smtplib.SMTPException, OSError, ValueError):

            logger.exception("Registration email failed")

            msg = "Registration successful! Confirmation email could not be sent."

        return render(request, "register.html", {
            "msg": msg,
            "msg_type": "success"
        })

        
def contact(request):
    return render(request, "contact.html")


# Login

def login(request):
    if request.method == "GET":
        return render(request, "login.html", {"msg": ""})

    else:
        emailid = request.POST.get("emailid")
        pwd = request.POST.get("pwd")

        res = models.mstuser1.objects.filter(
            emailid=emailid,
            pwd=pwd
        )

        if len(res) > 0:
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


# Admin Dashboard

def adminhome(request):
    emailid = request.session.get("emailid")
    role = request.session.get("role")
    name = request.session.get("name")

    if role != "admin" or not emailid:
        return redirect("/login/")

    # Student Statistics
    total_students = models.mstuser1.objects.filter(
        role="student"
    ).count()

    # Assignment Statistics
    total_assignments = models.assignment.objects.count()
    pending_assignments = models.assignment.objects.filter(
        status1__iexact="pending"
    ).count()
    checked_assignments = models.assignment.objects.filter(
        status1__iexact="checked"
    ).count()

    # Solution Statistics
    total_solutions = models.solution.objects.count()
    pending_solutions = models.solution.objects.filter(
        status1__iexact="pending"
    ).count()

    # Assignment Completion Percentage
    completion_rate = round(
        checked_assignments / total_assignments * 100
    ) if total_assignments else 0

    # Recent 5 Assignments
    recent_assignments = models.assignment.objects.order_by(
        "-submitdate", "-assignmentno"
    )[:5]

    return render(request, "adminhome.html", {
        "role": role,
        "emailid": emailid,
        "name": name,
        "total_students": total_students,
        "total_assignments": total_assignments,
        "pending_assignments": pending_assignments,
        "checked_assignments": checked_assignments,
        "total_solutions": total_solutions,
        "pending_solutions": pending_solutions,
        "completion_rate": completion_rate,
        "recent_assignments": recent_assignments
    })


# Logout

def logout1(request):
    logout(request)
    return redirect("/")


# Student List

def studentlist(request):
    role = request.session.get("role")

    if role != "admin":
        return redirect("/login/")

    result = models.mstuser1.objects.filter(
        role="student"
    )

    return render(request, "studentslist.html", {
        "result": result
    })


# Student Home

def studenthome(request):
    emailid = request.session.get("emailid")
    role = request.session.get("role")
    name = request.session.get("name")

    if role != "student" or not emailid:
        return redirect("/login/")

    assignments = models.assignment.objects.filter(emailid=emailid)

    total_assignments = assignments.count()
    checked_assignments = assignments.filter(status1__iexact="checked").count()
    pending_assignments = assignments.filter(status1__iexact="pending").count()
    submitted_solutions = models.solution.objects.filter(emailid=emailid).count()

    completion_rate = round(checked_assignments / total_assignments * 100) if total_assignments else 0

    recent_assignments = assignments.order_by("-submitdate", "-assignmentno")[:5]

    return render(request, "studenthome.html", {
        "role": role,
        "emailid": emailid,
        "name": name,
        "total_assignments": total_assignments,
        "checked_assignments": checked_assignments,
        "pending_assignments": pending_assignments,
        "submitted_solutions": submitted_solutions,
        "completion_rate": completion_rate,
        "recent_assignments": recent_assignments
    })


# Add Assignment

def addassignment(request):
    role = request.session.get("role")
    emailid = request.session.get("emailid")

    if role != "student" or not emailid:
        return redirect("/login/")

    submitdate = datetime.date.today()

    context = {
        "msg": "",
        "emailid": emailid,
        "submitdate": submitdate
    }

    if request.method == "GET":
        return render(request, "addassignment.html", context)

    else:
        assigntitle = request.POST.get(
            "assigntitle", ""
        ).strip()

        filename = request.FILES.get("filename")

        if not assigntitle or len(assigntitle) > 25 or not filename:
            context["msg"] = "Please enter a valid title and select a file"

            return render(
                request,
                "addassignment.html",
                context
            )

        fs = FileSystemStorage()

        filename = fs.save(
            filename.name,
            filename,
            max_length=50
        )

        res = models.assignment(
            assigntitle=assigntitle,
            submitdate=submitdate,
            emailid=emailid,
            filename=filename,
            status1="pending"
        )

        res.save()

        context["msg"] = "Assignment uploaded successfully"

        return render(
            request,
            "addassignment.html",
            context
        )


# Assignment List

def assignmentlist(request):
    role = request.session.get("role")

    if role != "admin":
        return redirect("/login/")

    result = models.assignment.objects.all()

    return render(request, "assignmentlist.html", {
        "result": result
    })


# Pending Assignment List

def pendinglist(request):
    role = request.session.get("role")

    if role != "admin":
        return redirect("/login/")

    result = models.assignment.objects.filter(
        status1__iexact="pending"
    )

    return render(request, "pendinglist.html", {
        "result": result
    })


# Student Solution Panel

def solution(request):
    role = request.session.get("role")
    emailid = request.session.get("emailid")
    name = request.session.get("name")

    if role != "student" or not emailid:
        return redirect("/login/")

    result = models.assignment.objects.filter(
        emailid=emailid
    )

    msg = ""

    if request.method == "POST":

        assignmentno = request.POST.get("assignmentno")

        solutiontext = request.POST.get(
            "solutiontext", ""
        ).strip()

        filename = request.FILES.get("filename")

        selected = None

        if assignmentno and assignmentno.isdecimal():
            selected = result.filter(
                assignmentno=assignmentno
            ).first()

        if selected is None:
            msg = "Please select a valid assignment"

        elif not solutiontext and not filename:
            msg = "Please write a solution or upload a file"

        elif models.solution.objects.filter(
            assignment=selected
        ).exists():

            msg = "Solution already submitted"

        else:
            res = models.solution(
                assignment=selected,
                emailid=emailid,
                solutiontext=solutiontext,
                filename=filename or "",
                status1="pending"
            )

            res.save()

            msg = "Solution submitted successfully"

    solutions = models.solution.objects.filter(
        emailid=emailid
    )

    return render(request, "solution.html", {
        "result": result,
        "solutions": solutions,
        "emailid": emailid,
        "name": name,
        "role": role,
        "msg": msg
    })


# Admin Solution List

def solutionlist(request):
    role = request.session.get("role")

    if role != "admin":
        return redirect("/login/")

    result = models.solution.objects.all()

    return render(request, "solutionlist.html", {
        "result": result
    })


# View Solution and Update Status

@require_POST
def viewsolution(request, srno):
    role = request.session.get("role")

    if role != "admin":
        return redirect("/login/")

    res = get_object_or_404(
        models.solution,
        solutionno=srno
    )

    if res.filename:

        if not res.filename.storage.exists(res.filename.name):

            return render(request, "solutionlist.html", {
                "result": models.solution.objects.all(),
                "msg": "Solution file not found"
            })

    with transaction.atomic():

        res.status1 = "checked"
        res.save(update_fields=["status1"])

        res.assignment.status1 = "checked"
        res.assignment.save(update_fields=["status1"])

    if res.filename:
        return redirect(res.filename.url)

    return redirect("/solutionlist/")


# Download Assignment and Solution Files

def download_file(request, filename):
    role = request.session.get("role")
    emailid = request.session.get("emailid")

    if role not in ["admin", "student"]:
        return redirect("/login/")

    assignments = models.assignment.objects.filter(
        filename=filename
    )

    solutions = models.solution.objects.filter(
        filename=filename
    )

    if role == "student":

        if not emailid:
            return redirect("/login/")

        assignments = assignments.filter(
            emailid=emailid
        )

        solutions = solutions.filter(
            emailid=emailid
        )

    if not assignments.exists() and not solutions.exists():
        raise Http404("File Not Found")

    fs = FileSystemStorage(
        location=settings.MEDIA_ROOT
    )

    try:
        file = fs.open(filename, "rb")

        return FileResponse(
            file,
            as_attachment=True,
            filename=os.path.basename(filename)
        )

    except (OSError, SuspiciousFileOperation):
        raise Http404("File Not Found")


def updateprofile(request):
    role = request.session.get("role")
    emailid = request.session.get("emailid")

    if role != "student" or not emailid:
        return redirect("/login/")

    try:
        student = models.mstuser1.objects.get(
            emailid=emailid,
            role="student"
        )
    except models.mstuser1.DoesNotExist:
        return redirect("/login/")
    except models.mstuser1.MultipleObjectsReturned:
        raise Http404("Duplicate student profiles found. Contact admin.")

    context = {
        "name": student.name,
        "role": role,
        "emailid": student.emailid,
        "profile_name": student.name,
        "profile_mobile": str(student.mobile).zfill(10),
        "msg": "",
        "msg_type": ""
    }

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        mobile = request.POST.get("mobile", "").strip()

        context["profile_name"] = name
        context["profile_mobile"] = mobile

        if not name or len(name) > 30:
            context["msg"] = "Enter a valid name (1-30 characters)."
            context["msg_type"] = "danger"

        elif len(mobile) != 10 or not mobile.isascii() or not mobile.isdecimal():
            context["msg"] = "Enter a valid 10-digit mobile number."
            context["msg_type"] = "danger"

        else:
            student.name = name
            student.mobile = int(mobile)

            student.save(update_fields=["name", "mobile"])

            request.session["name"] = student.name

            context["name"] = student.name
            context["msg"] = "Profile updated successfully!"
            context["msg_type"] = "success"

    return render(request, "updateprofile.html", context)


# Session Checking Middleware

def sessioncheck_middleware(get_response):

    def middleware(request):

        role = request.session.get("role")
        emailid = request.session.get("emailid")
        path = request.path_info

        # Student Protected Pages

        student_pages = [
            "/studenthome/",
            "/addassignment/",
            "/solution/",
            "/updateprofile/"
        ]

        # Admin Protected Pages

        admin_pages = [
            "/adminhome/",
            "/studentslist/",
            "/assignmentlist/",
            "/pendinglist/",
            "/solutionlist/"
        ]

        # Student Session Checking

        if path in student_pages:

            if role != "student" or not emailid:
                return redirect("/login/")

        # Admin Session Checking

        if path in admin_pages or path.startswith("/viewsolution/"):

            if role != "admin" or not emailid:
                return redirect("/login/")

        # File Download Session Checking

        if path.startswith("/download/"):

            if role not in ["admin", "student"] or not emailid:
                return redirect("/login/")

        response = get_response(request)

        return response

    return middleware


