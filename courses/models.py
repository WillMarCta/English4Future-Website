from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    """Represents a CEFR-level English course (A1 to B2)."""

    CEFR_LEVEL_CHOICES = [
        ('A1', 'A1 - Beginner'),
        ('A2', 'A2 - Elementary'),
        ('B1', 'B1 - Intermediate'),
        ('B2', 'B2 - Upper-Intermediate'),
    ]

    name = models.CharField(max_length=100)
    cefr_level = models.CharField(
        max_length=2,
        choices=CEFR_LEVEL_CHOICES,
        default='A1',
    )
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['order', 'cefr_level']

    def __str__(self):
        """Return a readable representation of the course."""
        return f"{self.cefr_level} - {self.name}"


class Unit(models.Model):
    """Represents a thematic unit inside a CEFR course."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='units',
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    objectives = models.TextField(
        blank=True,
        help_text='Enter one learning objective per line.',
    )
    order = models.PositiveIntegerField(default=1)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_units',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        """Return a readable representation of the unit."""
        return f"{self.course.cefr_level} - Unit {self.order}: {self.title}"


class Lesson(models.Model):
    """Represents a single lesson inside a unit."""

    unit = models.ForeignKey(
        Unit,
        on_delete=models.CASCADE,
        related_name='lessons',
    )
    title = models.CharField(max_length=150)
    content = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    audio_file = models.FileField(
        upload_to='courses/audio/',
        blank=True,
        null=True,
    )
    order = models.PositiveIntegerField(default=1)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_lessons',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        """Return a readable representation of the lesson."""
        return f"Unit {self.unit.order} - {self.title}"


class LessonMaterial(models.Model):
    """Represents a downloadable file or external link attached to a lesson."""

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='materials',
    )
    title = models.CharField(max_length=150)
    file = models.FileField(
        upload_to='courses/materials/',
        blank=True,
        null=True,
    )
    external_url = models.URLField(blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='uploaded_materials',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return a readable representation of the material."""
        return f"{self.lesson.title} - {self.title}"


class LessonProgress(models.Model):
    """Tracks whether a student has completed a lesson."""

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='lesson_progress',
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='progress_records',
    )
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'lesson')

    def __str__(self):
        """Return a readable representation of the student's lesson progress."""
        status = 'Completed' if self.completed else 'In Progress'
        return f"{self.student.username} - {self.lesson.title} ({status})"