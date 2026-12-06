from django.db import migrations


def seed_courses(apps, schema_editor):
    """Create the four default CEFR courses (A1 to B2) if they do not exist."""
    Course = apps.get_model('courses', 'Course')
    default_courses = [
        {
            'cefr_level': 'A1',
            'name': 'Beginner',
            'description': 'Build foundational vocabulary and everyday grammar.',
            'order': 1,
        },
        {
            'cefr_level': 'A2',
            'name': 'Elementary',
            'description': 'Develop confidence in routine conversations.',
            'order': 2,
        },
        {
            'cefr_level': 'B1',
            'name': 'Intermediate',
            'description': 'Express opinions and understand main points clearly.',
            'order': 3,
        },
        {
            'cefr_level': 'B2',
            'name': 'Upper-Intermediate',
            'description': 'Communicate fluently on complex topics.',
            'order': 4,
        },
    ]

    for data in default_courses:
        Course.objects.get_or_create(
            cefr_level=data['cefr_level'],
            defaults={
                'name': data['name'],
                'description': data['description'],
                'order': data['order'],
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0003_lesson_lessonmaterial_unit_lesson_unit_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_courses, migrations.RunPython.noop),
    ]
