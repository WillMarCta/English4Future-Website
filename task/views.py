from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from users.models import Profile
from users.decorators import is_student, is_teacher
from .models import Task
from django.utils import timezone
from datetime import timedelta

# Create your views here.

@is_student
def task_list(request):
    """Display pending and completed tasks assigned to the logged-in student."""
    pending_tasks = Task.objects.filter(user=request.user, completed_by_student=False).order_by('-created_at')
    completed_tasks = Task.objects.filter(user=request.user, completed_by_student=True).order_by('-created_at')
    return render(request, 'student_tasks.html', {
        "pending_tasks": pending_tasks,
        "completed_tasks": completed_tasks,
        "now": timezone.now(),
    })

@is_teacher
def manage_tasks(request):
    """Create new tasks and display active and previously reviewed tasks for the teacher."""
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

    tasks = Task.objects.filter(created_by=request.user, completed_by_teacher=False).select_related('user').order_by('-created_at')
    previous_tasks = Task.objects.filter(created_by=request.user, completed_by_teacher=True).select_related('user').order_by('-created_at')
    students = Profile.objects.filter(teacher=request.user).select_related('user')
    return render(request, 'manage_tasks.html', {
        'tasks': tasks,
        'previous_tasks': previous_tasks,
        'students': students,
    })

@is_teacher
def delete_task(request, task_id):
    """Delete a task created by the teacher if the student has not completed it yet."""
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id, created_by=request.user)
        if not task.completed_by_student:
            task.delete()
    return redirect('manage_tasks')

@is_student
def complete_by_student(request, task_id):
    """Submit a task with optional comment and attachment."""
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.student_comment = request.POST.get('student_comment', '')
        if 'attachment' in request.FILES:
            task.attachment = request.FILES['attachment']
        task.completed_by_student = True
        task.save()
    return redirect('task_list')

@is_teacher
def edit_task(request, task_id):
    """Edit a pending task's details before the student submits it."""
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id, created_by=request.user)
        if not task.completed_by_student:
            title = request.POST.get('title')
            student_id = request.POST.get('student_id')
            if title and student_id:
                task.title = title
                task.description = request.POST.get('description', '')
                task.user = get_object_or_404(User, id=student_id)
                task.deadline = request.POST.get('deadline') or None
                task.save()
    return redirect('manage_tasks')

@is_teacher
def review_task(request, task_id):
    """Approve a submitted task with optional score or return it for student revision."""
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id, created_by=request.user)
        if task.completed_by_student:
            action = request.POST.get('action')
            task.teacher_feedback = request.POST.get('teacher_feedback', '')
            if action == 'approve':
                task.score = request.POST.get('score', '')
                task.completed_by_teacher = True
                task.save()
            elif action == 'return':
                new_deadline = request.POST.get('new_deadline')
                if new_deadline:
                    task.deadline = new_deadline
                else:
                    task.deadline = timezone.now() + timedelta(hours=24)
                task.completed_by_student = False
                task.completed_by_teacher = False
                task.save()
    return redirect('manage_tasks')

@is_student
def edit_submission(request, task_id):
    """Allow student to edit comment or attachment before the deadline and teacher approval."""
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id, user=request.user)
        within_deadline = task.deadline is None or timezone.now() <= task.deadline
        if within_deadline and not task.completed_by_teacher:
            task.student_comment = request.POST.get('student_comment', '')
            if request.POST.get('remove_attachment') == 'on' and task.attachment:
                task.attachment.delete(save=False)
                task.attachment = None
            if 'attachment' in request.FILES:
                if task.attachment:
                    task.attachment.delete(save=False)
                task.attachment = request.FILES['attachment']
            task.save()
    return redirect('task_list')