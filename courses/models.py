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
