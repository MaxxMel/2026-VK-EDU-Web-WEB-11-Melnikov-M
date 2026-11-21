from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.shortcuts import redirect
from django.urls import reverse

from .forms import (
    AnswerForm,
    AnswerVoteForm,
    CorrectAnswerForm,
    QuestionForm,
    QuestionVoteForm,
)
from .models import Question, Tag
from .utils import paginate


def index(request):
    page = paginate(Question.objects.new(request.user), request)
    return render(request, 'questions/index.html', {'page_obj': page})


def hot(request):
    page = paginate(Question.objects.best(request.user), request)
    return render(request, 'questions/hot.html', {'page_obj': page})


def tag(request, tag_name):
    tag_object = get_object_or_404(Tag, name__iexact=tag_name)
    page = paginate(Question.objects.by_tag(tag_object, request.user), request)
    context = {'page_obj': page, 'tag_name': tag_object.name}
    return render(request, 'questions/tag.html', context)


def question(request, question_id):
    question_data = get_object_or_404(
        Question.objects.with_details(request.user), pk=question_id
    )
    if request.method == 'POST' and not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    form = AnswerForm(
        request.POST or None,
        author=request.user,
        question=question_data,
    )
    if request.method == 'POST' and form.is_valid():
        return redirect(form.save().get_absolute_url())
    page = paginate(
        question_data.answers.with_authors(request.user),
        request,
    )
    context = {'question': question_data, 'page_obj': page, 'form': form}
    return render(request, 'questions/question.html', context)


@login_required
def ask(request):
    form = QuestionForm(request.POST or None, author=request.user)
    if request.method == 'POST' and form.is_valid():
        return redirect(form.save())
    return render(request, 'questions/ask.html', {'form': form})


def _ajax_form_response(request, form_class, result_name):
    if request.method != 'POST':
        return JsonResponse(
            {'ok': False, 'error': 'Разрешён только POST-запрос.'},
            status=405,
        )
    if not request.user.is_authenticated:
        return JsonResponse(
            {
                'ok': False,
                'error': 'Необходимо войти в аккаунт.',
                'login_url': reverse('core:login'),
            },
            status=401,
        )
    form = form_class(request.POST, user=request.user)
    if not form.is_valid():
        return JsonResponse(
            {'ok': False, 'errors': form.errors.get_json_data()},
            status=400,
        )
    try:
        result = form.save()
    except ValidationError as error:
        return JsonResponse(
            {'ok': False, 'error': '; '.join(error.messages)},
            status=400,
        )
    return JsonResponse({'ok': True, result_name: result})


def vote_question(request):
    return _ajax_form_response(request, QuestionVoteForm, 'rating')


def vote_answer(request):
    return _ajax_form_response(request, AnswerVoteForm, 'rating')


def mark_correct(request):
    return _ajax_form_response(request, CorrectAnswerForm, 'answer_id')
