from django.contrib import admin

from .models import Card, StudySession, Topic


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'difficulty', 'average_mastery')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'description', 'learning_goal')
    list_filter = ('subject', 'difficulty')


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('term', 'topic', 'translation', 'mastery', 'updated_at')
    search_fields = ('term', 'translation', 'hint')
    list_filter = ('topic', 'mastery')


@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ('topic', 'score', 'correct_answers', 'questions_count', 'badge', 'created_at')
    list_filter = ('badge', 'topic')
