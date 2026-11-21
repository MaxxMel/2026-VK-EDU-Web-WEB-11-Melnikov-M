from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F

from .models import (
    Answer,
    AnswerLike,
    Question,
    QuestionLike,
    Tag,
)


class QuestionForm(forms.ModelForm):
    tags = forms.CharField(
        label='Теги',
        max_length=200,
        help_text='Укажите от одного до трёх тегов через запятую.',
    )

    class Meta:
        model = Question
        fields = ('title', 'text', 'tags')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Как построить лунный парк?',
            }),
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 10,
                'placeholder': 'Подробно опишите проблему',
            }),
        }

    def __init__(self, *args, author, **kwargs):
        self.author = author
        super().__init__(*args, **kwargs)
        self.fields['tags'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'python, django, forms',
        })

    def clean_tags(self):
        names = {
            name.strip().lower()
            for name in self.cleaned_data['tags'].split(',')
            if name.strip()
        }
        if not names:
            raise ValidationError('Укажите хотя бы один тег.')
        if len(names) > 3:
            raise ValidationError('Можно указать не более трёх тегов.')
        if any(len(name) > 64 for name in names):
            raise ValidationError('Название тега не должно превышать 64 символа.')
        return sorted(names)

    def save(self, commit=True):
        question = super().save(commit=False)
        question.author = self.author
        if commit:
            question.save()
            tags = [
                Tag.objects.get_or_create(name=name)[0]
                for name in self.cleaned_data['tags']
            ]
            question.tags.set(tags)
        return question


class AnswerForm(forms.ModelForm):
    class Meta:
        model = Answer
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'maxlength': 3000,
                'placeholder': 'Введите ваш ответ...',
            }),
        }

    def __init__(self, *args, author, question, **kwargs):
        self.author = author
        self.question = question
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        answer = super().save(commit=False)
        answer.author = self.author
        answer.question = self.question
        if commit:
            answer.save()
        return answer


class QuestionVoteForm(forms.Form):
    question = forms.ModelChoiceField(queryset=Question.objects.all())
    value = forms.TypedChoiceField(
        choices=((-1, 'Дизлайк'), (1, 'Лайк')),
        coerce=int,
    )

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        question = cleaned_data.get('question')
        if question and QuestionLike.objects.filter(
            user=self.user,
            question=question,
        ).exists():
            raise ValidationError('Вы уже оценили этот вопрос.')
        return cleaned_data

    @transaction.atomic
    def save(self):
        question = Question.objects.select_for_update().get(
            pk=self.cleaned_data['question'].pk
        )
        _, created = QuestionLike.objects.get_or_create(
            user=self.user,
            question=question,
            defaults={'value': self.cleaned_data['value']},
        )
        if not created:
            raise ValidationError('Вы уже оценили этот вопрос.')
        Question.objects.filter(pk=question.pk).update(
            rating=F('rating') + self.cleaned_data['value']
        )
        question.refresh_from_db(fields=('rating',))
        return question.rating


class AnswerVoteForm(forms.Form):
    answer = forms.ModelChoiceField(queryset=Answer.objects.all())
    value = forms.TypedChoiceField(
        choices=((-1, 'Дизлайк'), (1, 'Лайк')),
        coerce=int,
    )

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        answer = cleaned_data.get('answer')
        if answer and AnswerLike.objects.filter(
            user=self.user,
            answer=answer,
        ).exists():
            raise ValidationError('Вы уже оценили этот ответ.')
        return cleaned_data

    @transaction.atomic
    def save(self):
        answer = Answer.objects.select_for_update().get(
            pk=self.cleaned_data['answer'].pk
        )
        _, created = AnswerLike.objects.get_or_create(
            user=self.user,
            answer=answer,
            defaults={'value': self.cleaned_data['value']},
        )
        if not created:
            raise ValidationError('Вы уже оценили этот ответ.')
        Answer.objects.filter(pk=answer.pk).update(
            rating=F('rating') + self.cleaned_data['value']
        )
        answer.refresh_from_db(fields=('rating',))
        return answer.rating


class CorrectAnswerForm(forms.Form):
    question = forms.ModelChoiceField(queryset=Question.objects.all())
    answer = forms.ModelChoiceField(queryset=Answer.objects.all())

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        question = cleaned_data.get('question')
        answer = cleaned_data.get('answer')
        if question and question.author_id != self.user.pk:
            raise ValidationError(
                'Только автор вопроса может выбрать правильный ответ.'
            )
        if question and answer and answer.question_id != question.pk:
            raise ValidationError('Ответ не относится к этому вопросу.')
        if answer and answer.is_correct:
            raise ValidationError('Этот ответ уже отмечен как правильный.')
        return cleaned_data

    @transaction.atomic
    def save(self):
        question = Question.objects.select_for_update().get(
            pk=self.cleaned_data['question'].pk
        )
        Answer.objects.filter(question=question, is_correct=True).update(
            is_correct=False
        )
        answer = self.cleaned_data['answer']
        answer.is_correct = True
        answer.save(update_fields=('is_correct',))
        return answer.pk
