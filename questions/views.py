from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.shortcuts import render


def paginate(objects_list, request, per_page=10):
    paginator = Paginator(objects_list, per_page)
    page_number = request.GET.get('page', 1)

    try:
        page = paginator.page(page_number)
    except PageNotAnInteger:
        page = paginator.page(1)
    except EmptyPage:
        page = paginator.page(paginator.num_pages)

    return page


def make_questions():
    tags = [
        ['python', 'django'],
        ['html', 'bootstrap'],
        ['black-jack', 'bender'],
    ]
    questions = []

    for question_id in range(1, 31):
        questions.append({
            'id': question_id,
            'title': f'How to solve problem #{question_id}?',
            'text': (
                'This is sample question text. It will be replaced with '
                'data from the database in the next homework.'
            ),
            'rating': 31 - question_id,
            'answers_count': question_id % 7,
            'tags': tags[(question_id - 1) % len(tags)],
        })

    return questions


def index(request):
    page = paginate(make_questions(), request)
    return render(request, 'questions/index.html', {'page_obj': page})


def hot(request):
    questions = sorted(
        make_questions(),
        key=lambda question: question['rating'],
        reverse=True,
    )
    page = paginate(questions, request)
    return render(request, 'questions/hot.html', {'page_obj': page})


def tag(request, tag_name):
    questions = [
        question for question in make_questions()
        if tag_name.lower() in question['tags']
    ]
    page = paginate(questions, request)
    return render(
        request,
        'questions/tag.html',
        {'page_obj': page, 'tag_name': tag_name},
    )


def question(request, question_id):
    question_data = next(
        (
            item for item in make_questions()
            if item['id'] == question_id
        ),
        {
            'id': question_id,
            'title': f'Question #{question_id}',
            'text': 'This is a sample question.',
            'rating': 5,
            'tags': ['python', 'django'],
        },
    )
    answers = [
        {
            'id': answer_id,
            'text': f'Sample answer #{answer_id} for this question.',
            'rating': 11 - answer_id,
            'is_correct': answer_id == 1,
        }
        for answer_id in range(1, 24)
    ]
    page = paginate(answers, request)
    return render(
        request,
        'questions/question.html',
        {'question': question_data, 'page_obj': page},
    )


def ask(request):
    return render(request, 'questions/ask.html')
