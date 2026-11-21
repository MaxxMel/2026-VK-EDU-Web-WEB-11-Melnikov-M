import uuid
from pathlib import Path

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models


def avatar_upload_path(instance, filename):
    extension = Path(filename).suffix.lower()
    return f'avatars/{uuid.uuid4().hex}{extension}'


def validate_avatar_size(avatar):
    max_size = 5 * 1024 * 1024
    if avatar.size > max_size:
        raise ValidationError('Размер аватара не должен превышать 5 МБ.')


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='пользователь',
    )
    avatar = models.ImageField(
        'аватар',
        upload_to=avatar_upload_path,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=('jpg', 'jpeg', 'png', 'webp'),
                message='Допустимы только JPG, PNG и WebP.',
            ),
            validate_avatar_size,
        ],
    )

    class Meta:
        verbose_name = 'профиль'
        verbose_name_plural = 'профили'

    def __str__(self):
        return f'Профиль {self.user.username}'
