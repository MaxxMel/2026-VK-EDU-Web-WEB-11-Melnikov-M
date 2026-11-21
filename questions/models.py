import math

from django.contrib.auth.models import User
from django.db import models
from django.db.models import Count, OuterRef, Subquery
from django.urls import reverse


class Tag(models.Model):
    name = models.CharField('название', max_length=64, unique=True)

    class Meta:
        ordering = ('name',)
        verbose_name = 'тег'
        verbose_name_plural = 'теги'

    def __str__(self):
        return self.name


class QuestionQuerySet(models.QuerySet):
    def with_user_vote(self, user):
        if user is None or not user.is_authenticated:
            return self.annotate(
                user_vote=models.Value(
                    None,
                    output_field=models.SmallIntegerField(),
                )
            )
        votes = QuestionLike.objects.filter(
            user=user,
            question_id=OuterRef('pk'),
        ).values('value')
        return self.annotate(user_vote=Subquery(votes[:1]))

    def with_list_data(self):
        return (
            self.select_related('author', 'author__profile')
            .prefetch_related('tags')
            .annotate(answers_count=Count('answers', distinct=True))
        )

    def new(self, user=None):
        return self.with_list_data().with_user_vote(user).order_by('-created_at')

    def best(self, user=None):
        return self.with_list_data().with_user_vote(user).order_by(
            '-rating',
            '-created_at',
        )

    def by_tag(self, tag, user=None):
        return self.with_list_data().with_user_vote(user).filter(
            tags=tag
        ).order_by('-created_at')

    def with_details(self, user=None):
        return self.select_related(
            'author',
            'author__profile',
        ).prefetch_related('tags').with_user_vote(user)


class QuestionManager(models.Manager.from_queryset(QuestionQuerySet)):
    pass


class Question(models.Model):
    title = models.CharField('заголовок', max_length=200)
    text = models.TextField('текст')
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='автор',
    )
    tags = models.ManyToManyField(
        Tag,
        related_name='questions',
        blank=True,
        verbose_name='теги',
    )
    rating = models.IntegerField('рейтинг', default=0, db_index=True)
    created_at = models.DateTimeField(
        'дата создания',
        auto_now_add=True,
        db_index=True,
    )

    objects = QuestionManager()

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'вопрос'
        verbose_name_plural = 'вопросы'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('questions:question', kwargs={'question_id': self.pk})


class AnswerQuerySet(models.QuerySet):
    def with_authors(self, user=None):
        queryset = self.select_related('author', 'author__profile')
        if user is None or not user.is_authenticated:
            return queryset.annotate(
                user_vote=models.Value(
                    None,
                    output_field=models.SmallIntegerField(),
                )
            )
        votes = AnswerLike.objects.filter(
            user=user,
            answer_id=OuterRef('pk'),
        ).values('value')
        return queryset.annotate(user_vote=Subquery(votes[:1]))


class Answer(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name='вопрос',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name='автор',
    )
    text = models.TextField('текст')
    rating = models.IntegerField('рейтинг', default=0, db_index=True)
    is_correct = models.BooleanField('правильный ответ', default=False)
    created_at = models.DateTimeField('дата создания', auto_now_add=True)

    objects = AnswerQuerySet.as_manager()

    class Meta:
        ordering = ('created_at',)
        indexes = [
            models.Index(
                fields=('question', 'created_at'),
                name='answer_question_created_idx',
            ),
        ]
        verbose_name = 'ответ'
        verbose_name_plural = 'ответы'

    def __str__(self):
        return f'Ответ #{self.pk} на вопрос #{self.question_id}'

    def get_absolute_url(self, per_page=10):
        position = self.question.answers.filter(
            created_at__lte=self.created_at
        ).count()
        page_number = max(1, math.ceil(position / per_page))
        question_url = self.question.get_absolute_url()
        return f'{question_url}?page={page_number}#answer-{self.pk}'


class QuestionLike(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='question_likes',
        verbose_name='пользователь',
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name='вопрос',
    )
    value = models.SmallIntegerField(
        'оценка',
        choices=((-1, 'Дизлайк'), (1, 'Лайк')),
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'question'),
                name='unique_user_question_like',
            ),
            models.CheckConstraint(
                condition=models.Q(value__in=(-1, 1)),
                name='question_like_value_valid',
            ),
        ]
        verbose_name = 'оценка вопроса'
        verbose_name_plural = 'оценки вопросов'

    def __str__(self):
        return f'{self.user}: {self.value} для вопроса #{self.question_id}'


class AnswerLike(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='answer_likes',
        verbose_name='пользователь',
    )
    answer = models.ForeignKey(
        Answer,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name='ответ',
    )
    value = models.SmallIntegerField(
        'оценка',
        choices=((-1, 'Дизлайк'), (1, 'Лайк')),
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'answer'),
                name='unique_user_answer_like',
            ),
            models.CheckConstraint(
                condition=models.Q(value__in=(-1, 1)),
                name='answer_like_value_valid',
            ),
        ]
        verbose_name = 'оценка ответа'
        verbose_name_plural = 'оценки ответов'

    def __str__(self):
        return f'{self.user}: {self.value} для ответа #{self.answer_id}'
