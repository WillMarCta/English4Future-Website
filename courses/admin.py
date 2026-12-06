from django.contrib import admin
from .models import Course, Unit, Lesson, LessonMaterial, LessonProgress


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Admin configuration for CEFR courses."""

    list_display = ('cefr_level', 'name', 'order', 'start_date', 'end_date')
    list_filter = ('cefr_level',)
    search_fields = ('name', 'description')
    ordering = ('order', 'cefr_level')


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    """Admin configuration for course units."""

    list_display = ('title', 'course', 'order', 'created_by', 'created_at')
    list_filter = ('course',)
    search_fields = ('title', 'description', 'objectives')
    ordering = ('course', 'order')


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    """Admin configuration for unit lessons."""

    list_display = ('title', 'unit', 'order', 'created_by', 'created_at')
    list_filter = ('unit__course',)
    search_fields = ('title', 'content')
    ordering = ('unit', 'order')


@admin.register(LessonMaterial)
class LessonMaterialAdmin(admin.ModelAdmin):
    """Admin configuration for lesson materials."""

    list_display = ('title', 'lesson', 'created_by', 'created_at')
    search_fields = ('title',)


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    """Admin configuration for student lesson progress."""

    list_display = ('student', 'lesson', 'completed', 'completed_at')
    list_filter = ('completed', 'lesson__unit__course')
    search_fields = ('student__username', 'lesson__title')