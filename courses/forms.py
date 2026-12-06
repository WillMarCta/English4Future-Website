import os
from django import forms
from django.core.exceptions import ValidationError
from .models import Lesson, LessonMaterial, Unit

MAX_FILE_SIZE_MB = 10
ALLOWED_AUDIO_EXTENSIONS = {'.mp3', '.wav', '.ogg', '.m4a'}
ALLOWED_MATERIAL_EXTENSIONS = {'.pdf', '.doc', '.docx', '.ppt', '.pptx', '.png', '.jpg', '.jpeg'}

INPUT_CLASS = 'w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none'


def validate_uploaded_file(uploaded_file, allowed_extensions):
    """Validate file size and extension for uploaded course files."""
    if not uploaded_file:
        return uploaded_file

    max_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
    if uploaded_file.size > max_bytes:
        raise ValidationError(f'File size must be under {MAX_FILE_SIZE_MB} MB.')

    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in allowed_extensions:
        allowed_list = ', '.join(sorted(allowed_extensions))
        raise ValidationError(f'Unsupported file type. Allowed: {allowed_list}')

    return uploaded_file


class UnitForm(forms.ModelForm):
    """Form for creating and editing course units."""

    class Meta:
        model = Unit
        fields = ['title', 'description', 'objectives', 'order']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLASS}),
            'description': forms.Textarea(attrs={'class': INPUT_CLASS, 'rows': 3}),
            'objectives': forms.Textarea(attrs={'class': INPUT_CLASS, 'rows': 4}),
            'order': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': 1}),
        }


class LessonForm(forms.ModelForm):
    """Form for creating and editing unit lessons."""

    class Meta:
        model = Lesson
        fields = ['title', 'content', 'video_url', 'audio_file', 'order']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLASS}),
            'content': forms.Textarea(attrs={'class': INPUT_CLASS, 'rows': 6}),
            'video_url': forms.URLInput(attrs={'class': INPUT_CLASS}),
            'audio_file': forms.ClearableFileInput(attrs={'class': INPUT_CLASS}),
            'order': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': 1}),
        }

    def clean_audio_file(self):
        """Validate the uploaded lesson audio file."""
        return validate_uploaded_file(self.cleaned_data.get('audio_file'), ALLOWED_AUDIO_EXTENSIONS)


class LessonMaterialForm(forms.ModelForm):
    """Form for uploading downloadable materials or external links."""

    class Meta:
        model = LessonMaterial
        fields = ['title', 'file', 'external_url']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLASS}),
            'file': forms.ClearableFileInput(attrs={'class': INPUT_CLASS}),
            'external_url': forms.URLInput(attrs={'class': INPUT_CLASS}),
        }

    def clean_file(self):
        """Validate the uploaded material file."""
        return validate_uploaded_file(self.cleaned_data.get('file'), ALLOWED_MATERIAL_EXTENSIONS)

    def clean(self):
        """Ensure at least a file or an external URL is provided."""
        cleaned_data = super().clean()
        if not cleaned_data.get('file') and not cleaned_data.get('external_url'):
            raise ValidationError('Please upload a file or provide an external URL.')
        return cleaned_data