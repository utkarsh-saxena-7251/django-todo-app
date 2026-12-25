from django.shortcuts import render,redirect,get_object_or_404
from .models import Task
from django.contrib import messages
from django.core.paginator import Paginator
from .forms import TaskForm
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

@login_required(login_url='user_login')
def home(request):
    form = TaskForm()
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request,"Task added successfully")
            return redirect("home")
        
        
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status","all")
    tasks = Task.objects.filter(user=request.user)
    if query:
        tasks = tasks.filter(title__icontains=query)

    if status == "pending":
        tasks = tasks.filter(completed = False)
    elif status == "completed":
        tasks = tasks.filter(completed = True)

    sort_by = request.GET.get("sort","all")
    if sort_by == "latest":
        tasks = tasks.order_by("-id")
    elif sort_by == "oldest":
        tasks = tasks.order_by("id")
    else:
        tasks = tasks.order_by("-id")

    paginator = Paginator(tasks, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)


    return render(request,"tasks/home.html", {
        "tasks":page_obj,
        "query":query,
        "status":status,
        "sort_by":sort_by,
        "form": form
        })


@login_required(login_url='user_login')
@require_POST
def delete_task(request, id):
        task = get_object_or_404(Task,id=id,user=request.user)
        task.delete()
        messages.success(request,'Task deleted successfully')
        return redirect("home")



@login_required(login_url='user_login')
def edit_task(request,id):
    task = get_object_or_404(Task,id=id,user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request,"Task Updated Successfully")
            return redirect("home")
    else:
        form = TaskForm(instance=task)

    return render(request, "tasks/edit.html",{
        "form": form
    })


@login_required(login_url='user_login')
@require_POST
def toggle_task(request,id):
        task = get_object_or_404(Task,id=id,user=request.user)
        completed = request.POST.get("completed")
        task.completed = completed == "True"
        task.save()
        return redirect("home")


def register(request):
     if request.method == "POST":
          form = UserCreationForm(request.POST)

          if form.is_valid():
               form.save()
               messages.success(request, "Account created successfully!")
               return redirect("user_login")

     else:
        form = UserCreationForm()
     return render(request,"tasks/register.html",{
          "form": form

     })


def user_login(request):
     if request.method == "POST":
          username = request.POST.get("username")
          password = request.POST.get("password")

          user = authenticate(
               request,
               username=username,
               password=password

          )

          if user is not None:
               login(request,user)
               messages.success(request,"Login Succesfully!")
               return redirect("home")
          else:
               messages.error(request,"Invalid username or password")

     return render(request, "tasks/login.html")


@login_required(login_url='user_login')
@require_POST
def user_logout(request):
     logout(request)
     messages.success(request,"Logged out successfully!")
     return redirect("user_login")

         

        
 

 








        






