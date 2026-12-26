from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from users.decorators import is_teacher_or_admin
from .forms import LessonForm, LessonMaterialForm, UnitForm
from .models import Course, Lesson, LessonMaterial, LessonProgress, Unit
from django.urls import reverse
from django.utils import timezone



@login_required
def courses(request):
    """Display all CEFR courses with unit, lesson, and progress counts."""
    all_courses = Course.objects.prefetch_related('units__lessons').all()
    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            student=request.user,
            completed=True,
        ).values_list('lesson_id', flat=True)
    )

    course_cards = []
    for course in all_courses:
        units = course.units.all()
        lesson_ids = [
            lesson.id
            for unit in units
            for lesson in unit.lessons.all()
        ]
        total_lessons = len(lesson_ids)
        completed_count = sum(1 for lid in lesson_ids if lid in completed_lesson_ids)
        progress_percent = int((completed_count / total_lessons) * 100) if total_lessons > 0 else 0

        course_cards.append({
            'course': course,
            'units_count': units.count(),
            'lessons_count': total_lessons,
            'progress_percent': progress_percent,
        })

    return render(request, 'courses.html', {'course_cards': course_cards})

@login_required
def course_detail(request, course_id):
    """Display course details with its units and lessons."""
    course = get_object_or_404(Course, id=course_id)
    units = list(course.units.prefetch_related('lessons__materials').all())
    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            student=request.user,
            completed=True,
        ).values_list('lesson_id', flat=True)
    )

    all_lessons = [lesson for unit in units for lesson in unit.lessons.all()]
    for index, lesson in enumerate(all_lessons):
        lesson.prev_lesson = all_lessons[index - 1] if index > 0 else None
        lesson.next_lesson = all_lessons[index + 1] if index < len(all_lessons) - 1 else None

    requested_id = request.GET.get('lesson')
    selected_lesson = next(
        (lesson for lesson in all_lessons if str(lesson.id) == requested_id),
        all_lessons[0] if all_lessons else None,
    )

    can_manage = (
        hasattr(request.user, 'profile')
        and request.user.profile.role in ('teacher', 'admin')
    )

    return render(
        request,
        'course_detail.html',
        {
            'course': course,
            'units': units,
            'all_lessons': all_lessons,
            'selected_lesson_id': selected_lesson.id if selected_lesson else None,
            'selected_unit_id': selected_lesson.unit_id if selected_lesson else None,
            'completed_lesson_ids': completed_lesson_ids,
            'can_manage': can_manage,
        },
    )


@is_teacher_or_admin
def unit_create(request, course_id):
    """Create a new unit inside a specific course."""
    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':
        form = UnitForm(request.POST)
        if form.is_valid():
            unit = form.save(commit=False)
            unit.course = course
            unit.created_by = request.user
            unit.save()
             
            return redirect('lesson_create', unit_id=unit.id)

    else:
        form = UnitForm()            

    return render(
        request,
        'unit_form.html',
        {
            'course': course,
            'form': form,
            'is_edit': False,
        },
    )

@is_teacher_or_admin
def unit_edit(request, unit_id):
    """Edit an existing unit inside a coure"""
    unit = get_object_or_404(Unit, id=unit_id)
    course = unit.course

    if request.method == 'POST':
        form = UnitForm(request.POST, instance=unit)
        if form.is_valid():
            form.save()
            return redirect('course_detail', course_id=course.id)
    else:
        form = UnitForm(instance=unit)

    return render(
        request,
        'unit_form.html',
        {
            'course': course,
            'form': form,
            'is_edit': True,
        },
    )

@is_teacher_or_admin
def unit_delete(request, unit_id):
    """Delete an existing unit."""
    unit = get_object_or_404(Unit, id=unit_id)
    course = unit.course

    if request.method == 'POST':
        unit.delete()

    return redirect('course_detail', course_id=course.id)


@is_teacher_or_admin
def lesson_create(request, unit_id):
    """Create a new lesson inside a specific unit"""
    unit = get_object_or_404(Unit, id=unit_id)
    course = unit.course

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.unit = unit
            lesson.created_by = request.user
            lesson.save()
            return redirect('course_detail', course_id=course.id)
    
    else: form = LessonForm() 

    return render(
        request, 
        'lesson_form.html',
        {
            'course': course,
            'unit': unit,
            'form': form,
            'is_edit': False,
        },

    )

@is_teacher_or_admin
def lesson_edit(request, lesson_id):
    """Edit an existing lesson inside a unit."""
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.unit.course

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES, instance=lesson)
        if form.is_valid():
            form.save()

    return redirect('course_detail', course_id=course.id)


@is_teacher_or_admin
def lesson_delete(request, lesson_id):
    """Delete an existing lesson."""
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.unit.course

    if request.method == 'POST':
        lesson.delete()

    return redirect('course_detail', course_id=course.id)

@is_teacher_or_admin
def material_add(request, lesson_id):
    """material add linked with lesson id"""
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.unit.course

    if request.method == 'POST':
        form = LessonMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.lesson = lesson
            material.created_by = request.user
            material.save()
    
    return redirect('course_detail', course_id=course.id)

@is_teacher_or_admin
def material_delete(request, material_id):
    """delete an existing material"""
    material = get_object_or_404(LessonMaterial, id=material_id)
    course = material.lesson.unit.course

    if request.method == 'POST':
        material.delete()

    return redirect('course_detail', course_id=course.id)

@login_required
def lesson_toggle_complete(request, lesson_id):
    """Toggle completion status of a lesson for the logged-in student."""
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.unit.course

    if request.method == 'POST':
        progress, _ = LessonProgress.objects.get_or_create(
            student=request.user,
            lesson=lesson,
        )
        progress.completed = not progress.completed
        progress.completed_at = timezone.now() if progress.completed else None
        progress.save()

    return redirect(f"{reverse('course_detail', args=[course.id])}?lesson={lesson.id}")