from django.contrib import admin

from .models import Answer, AnswerLike, Question, QuestionLike, Tag


class FirstLetterFilter(admin.SimpleListFilter):
    title = 'первая буква'
    parameter_name = 'first_letter'

    def lookups(self, request, model_admin):
        return tuple((letter, letter.upper()) for letter in 'abcdefghijklmnopqrstuvwxyz')

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(name__istartswith=self.value())
        return queryset


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    raw_id_fields = ('author',)
    fields = ('author', 'text', 'rating', 'is_correct', 'created_at')
    readonly_fields = ('created_at',)
    show_change_link = True


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)
    list_filter = (FirstLetterFilter,)
    ordering = ('name',)
    show_full_result_count = False


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'rating', 'created_at')
    search_fields = ('title', 'text', 'author__username', 'tags__name')
    list_filter = ('created_at',)
    raw_id_fields = ('author', 'tags')
    readonly_fields = ('created_at',)
    list_select_related = ('author',)
    inlines = (AnswerInline,)
    date_hierarchy = 'created_at'
    show_full_result_count = False


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'question',
        'author',
        'rating',
        'is_correct',
        'created_at',
    )
    search_fields = ('text', 'author__username', 'question__title')
    list_filter = ('is_correct', 'created_at')
    raw_id_fields = ('author', 'question')
    readonly_fields = ('created_at',)
    list_select_related = ('author', 'question')
    show_full_result_count = False


@admin.register(QuestionLike)
class QuestionLikeAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'question', 'value')
    search_fields = ('user__username', 'question__title')
    list_filter = ('value',)
    raw_id_fields = ('user', 'question')
    list_select_related = ('user', 'question')
    show_full_result_count = False


@admin.register(AnswerLike)
class AnswerLikeAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'answer', 'value')
    search_fields = ('user__username', 'answer__text')
    list_filter = ('value',)
    raw_id_fields = ('user', 'answer')
    list_select_related = ('user', 'answer')
    show_full_result_count = False
