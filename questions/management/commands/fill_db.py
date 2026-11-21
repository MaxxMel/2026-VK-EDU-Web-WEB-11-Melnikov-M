import random
import uuid

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from faker import Faker

from core.models import Profile
from questions.models import (
    Answer,
    AnswerLike,
    Question,
    QuestionLike,
    Tag,
)


class Command(BaseCommand):
    help = 'Наполняет базу тестовыми данными: fill_db <ratio>'

    outer_batch_size = 50_000
    database_batch_size = 5_000

    def add_arguments(self, parser):
        parser.add_argument(
            'ratio',
            type=int,
            help='Коэффициент количества создаваемых сущностей',
        )

    def handle(self, *args, **options):
        ratio = options['ratio']
        if ratio <= 0:
            raise CommandError('ratio должен быть положительным числом')

        self.fake = Faker('ru_RU')
        self.random = random.Random(42)
        self.run_id = uuid.uuid4().hex[:10]
        self.title_pool = [
            self.fake.sentence(nb_words=7)[:200] for _ in range(1_000)
        ]
        self.text_pool = [
            self.fake.paragraph(nb_sentences=4) for _ in range(1_000)
        ]

        user_ids = self.create_users(ratio)
        self.create_profiles(user_ids)
        tag_ids = self.create_tags(ratio)
        question_ids = self.create_questions(ratio * 10, user_ids)
        self.create_question_tags(question_ids, tag_ids)
        answer_ids = self.create_answers(
            ratio * 100,
            user_ids,
            question_ids,
        )
        self.create_likes(
            ratio * 200,
            user_ids,
            question_ids,
            answer_ids,
        )

        self.stdout.write(self.style.SUCCESS('База успешно наполнена'))

    def bulk_create(self, model, total, factory, collect_ids=False):
        objects_to_create = []
        created_ids = []

        for index in range(total):
            objects_to_create.append(factory(index))

            if len(objects_to_create) >= self.outer_batch_size:
                created = model.objects.bulk_create(
                    objects_to_create,
                    batch_size=self.database_batch_size,
                )
                if collect_ids:
                    created_ids.extend(item.pk for item in created)
                objects_to_create.clear()

        if objects_to_create:
            created = model.objects.bulk_create(
                objects_to_create,
                batch_size=self.database_batch_size,
            )
            if collect_ids:
                created_ids.extend(item.pk for item in created)

        self.stdout.write(f'{model._meta.verbose_name_plural}: {total}')
        return created_ids

    def create_users(self, total):
        return self.bulk_create(
            User,
            total,
            lambda index: User(
                username=f'user_{self.run_id}_{index}',
                email=f'user_{self.run_id}_{index}@example.com',
                first_name=self.fake.first_name(),
                last_name=self.fake.last_name(),
                password='!',
            ),
            collect_ids=True,
        )

    def create_profiles(self, user_ids):
        self.bulk_create(
            Profile,
            len(user_ids),
            lambda index: Profile(user_id=user_ids[index]),
        )

    def create_tags(self, total):
        return self.bulk_create(
            Tag,
            total,
            lambda index: Tag(
                name=f'{self.fake.word()}-{self.run_id}-{index}'[:64],
            ),
            collect_ids=True,
        )

    def create_questions(self, total, user_ids):
        return self.bulk_create(
            Question,
            total,
            lambda index: Question(
                title=self.title_pool[index % len(self.title_pool)],
                text=self.text_pool[index % len(self.text_pool)],
                author_id=user_ids[index % len(user_ids)],
                rating=self.random.randint(-20, 200),
            ),
            collect_ids=True,
        )

    def create_question_tags(self, question_ids, tag_ids):
        if not tag_ids:
            return

        through_model = Question.tags.through
        tags_per_question = min(3, len(tag_ids))
        total = len(question_ids) * tags_per_question

        def make_link(index):
            question_index, tag_offset = divmod(index, tags_per_question)
            tag_index = (question_index + tag_offset) % len(tag_ids)
            return through_model(
                question_id=question_ids[question_index],
                tag_id=tag_ids[tag_index],
            )

        self.bulk_create(through_model, total, make_link)

    def create_answers(self, total, user_ids, question_ids):
        return self.bulk_create(
            Answer,
            total,
            lambda index: Answer(
                question_id=question_ids[index % len(question_ids)],
                author_id=user_ids[(index * 7 + 1) % len(user_ids)],
                text=self.text_pool[(index * 3) % len(self.text_pool)],
                rating=self.random.randint(-10, 100),
                is_correct=index % 100 == 0,
            ),
            collect_ids=True,
        )

    def create_likes(
        self,
        requested_total,
        user_ids,
        question_ids,
        answer_ids,
    ):
        question_capacity = len(user_ids) * len(question_ids)
        answer_capacity = len(user_ids) * len(answer_ids)
        possible_total = question_capacity + answer_capacity
        total = min(requested_total, possible_total)

        if total < requested_total:
            self.stdout.write(
                self.style.WARNING(
                    'Для этого ratio невозможно создать требуемое число '
                    'уникальных оценок; создан максимально возможный объём.'
                )
            )

        question_like_count = min(total // 2, question_capacity)
        answer_like_count = total - question_like_count

        if answer_like_count > answer_capacity:
            extra = answer_like_count - answer_capacity
            question_like_count += extra
            answer_like_count = answer_capacity

        self.bulk_create(
            QuestionLike,
            question_like_count,
            lambda index: QuestionLike(
                user_id=user_ids[index % len(user_ids)],
                question_id=question_ids[index // len(user_ids)],
                value=1 if index % 5 else -1,
            ),
        )
        self.bulk_create(
            AnswerLike,
            answer_like_count,
            lambda index: AnswerLike(
                user_id=user_ids[index % len(user_ids)],
                answer_id=answer_ids[index // len(user_ids)],
                value=1 if index % 5 else -1,
            ),
        )
