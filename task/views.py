from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from users.models import Profile
from .models import Task

# Create your views here.


@login_required
def task_list(request):
    if request.user.profile.role == 'teacher':
        if request.method == 'POST':
            title = request.POST.get('title')
            description = request.POST.get('description', '')
            student_id = request.POST.get('student_id')
            deadline = request.POST.get('deadline') or None
            if title and student_id:
                student = get_object_or_404(User, id=student_id)
                Task.objects.create(
                    title=title,
                    description=description,
                    user=student,
                    created_by=request.user,
                    deadline=deadline,
                )
            return redirect('task_list')
        tasks = Task.objects.filter(created_by=request.user).select_related('user').order_by('-created_at')
        students = Profile.objects.filter(teacher=request.user).select_related('user')
        return render(request, 'manage_tasks.html', {
            'tasks': tasks,
            'students': students,
        })
    tasks = Task.objects.filter(user=request.user)
    return render(request, 'tasks.html', {"tasks": tasks})

@login_required 
def complete_by_student(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed_by_student = True
    task.save()
    return redirect('task_list')


