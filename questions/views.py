from django.shortcuts import get_object_or_404, render

from .models import Question, Tag
from .utils import paginate


def index(request):
    page = paginate(Question.objects.new(), request)
    return render(request, 'questions/index.html', {'page_obj': page})


def hot(request):
    page = paginate(Question.objects.best(), request)
    return render(request, 'questions/hot.html', {'page_obj': page})


def tag(request, tag_name):
    tag_object = get_object_or_404(Tag, name__iexact=tag_name)
    page = paginate(Question.objects.by_tag(tag_object), request)
    context = {'page_obj': page, 'tag_name': tag_object.name}
    return render(request, 'questions/tag.html', context)


def question(request, question_id):
    question_data = get_object_or_404(
        Question.objects.with_details(), pk=question_id
    )
    page = paginate(question_data.answers.with_authors(), request)
    context = {'question': question_data, 'page_obj': page}
    return render(request, 'questions/question.html', context)


def ask(request):
    return render(request, 'questions/ask.html')
