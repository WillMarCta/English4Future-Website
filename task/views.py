from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from users.models import Profile
from users.decorators import is_student, is_teacher
from .models import Task

# Create your views here.

@is_student
def task_list(request):
    tasks = Task.objects.filter(user=request.user)
    return render(request, 'tasks.html', {"tasks": tasks})

@is_teacher
def manage_tasks(request):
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
        return redirect('manage_tasks')
    tasks = Task.objects.filter(created_by=request.user).select_related('user').order_by('-created_at')
    students = Profile.objects.filter(teacher=request.user).select_related('user')
    return render(request, 'manage_tasks.html', {
        'tasks': tasks,
        'students': students,
    })

@is_teacher
def delete_task(requeste, task_id):
    """Delete a task created by the teacher."""
    if request.method == 'post':
        task = get_object_or_404(Task, id=task_id, created_by=request.user)
        task.delete()
    return redirect('manage_tasks')

@is_student
def complete_by_student(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed_by_student = True
    task.save()
    return redirect('task_list')

