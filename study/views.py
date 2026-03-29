from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView

from .forms import CardForm, QuizSetupForm, TopicForm
from .models import Card, StudySession, Topic
from .services import (
    adjust_mastery,
    check_answer,
    choose_questions,
    collect_statistics,
    finalize_session,
    get_prompt,
)


class HomeView(TemplateView):
    template_name = 'study/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['topics'] = Topic.objects.annotate(cards_total=Count('cards'))[:3]
        context['recent_sessions'] = StudySession.objects.select_related('topic')[:5]
        return context


class TopicListView(ListView):
    model = Topic
    template_name = 'study/topic_list.html'
    context_object_name = 'topics'

    def get_queryset(self):
        queryset = Topic.objects.annotate(cards_total=Count('cards'))
        subject = self.request.GET.get('subject')
        difficulty = self.request.GET.get('difficulty')
        if subject:
            queryset = queryset.filter(subject=subject)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['subject_choices'] = Topic.SUBJECT_CHOICES
        context['selected_subject'] = self.request.GET.get('subject', '')
        context['selected_difficulty'] = self.request.GET.get('difficulty', '')
        context['difficulty_options'] = range(1, 6)
        return context


class TopicDetailView(DetailView):
    model = Topic
    template_name = 'study/topic_detail.html'
    context_object_name = 'topic'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'


class TopicCreateView(CreateView):
    form_class = TopicForm
    template_name = 'study/topic_form.html'
    success_url = reverse_lazy('study:topic_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Тема добавлена. Теперь можно наполнять её карточками.')
        return response


class CardCreateView(CreateView):
    form_class = CardForm
    template_name = 'study/card_form.html'

    def get_initial(self):
        initial = super().get_initial()
        topic_slug = self.request.GET.get('topic')
        if topic_slug:
            initial['topic'] = Topic.objects.filter(slug=topic_slug).first()
        return initial

    def get_success_url(self):
        return reverse('study:topic_detail', kwargs={'slug': self.object.topic.slug})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Карточка сохранена. Она сразу появится в тренировке.')
        return response


class CardUpdateView(UpdateView):
    model = Card
    form_class = CardForm
    template_name = 'study/card_form.html'

    def get_success_url(self):
        return reverse('study:topic_detail', kwargs={'slug': self.object.topic.slug})

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Карточка обновлена.')
        return response


def statistics_view(request):
    topics = list(Topic.objects.all())
    sessions = list(StudySession.objects.select_related('topic'))
    context = collect_statistics(topics, sessions)
    context['recent_sessions'] = sessions[:10]
    context['topics'] = topics
    return render(request, 'study/statistics.html', context)


def quiz_setup_view(request):
    form = QuizSetupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        topic = form.cleaned_data['topic']
        questions = choose_questions(
            topic=topic,
            questions_count=form.cleaned_data['questions_count'],
            mode=form.cleaned_data['mode'],
        )
        request.session['quiz_state'] = {
            'topic_id': topic.id,
            'questions': questions,
            'current_index': 0,
            'review': [],
        }
        return redirect('study:quiz_play')
    return render(request, 'study/quiz_setup.html', {'form': form})


def quiz_play_view(request):
    quiz_state = request.session.get('quiz_state')
    if not quiz_state:
        messages.info(request, 'Сначала настройте тренировку.')
        return redirect('study:quiz_setup')

    topic = get_object_or_404(Topic, pk=quiz_state['topic_id'])
    questions = quiz_state['questions']
    current_index = quiz_state['current_index']

    if current_index >= len(questions):
        session = finalize_session(topic, quiz_state['review'])
        del request.session['quiz_state']
        messages.success(request, 'Тренировка завершена, результаты сохранены.')
        return redirect('study:quiz_result', pk=session.pk)

    question_data = questions[current_index]
    card = get_object_or_404(Card, pk=question_data['card_id'])

    if request.method == 'POST':
        user_answer = request.POST.get('user_answer', '').strip()
        if not user_answer:
            messages.error(request, 'Введите ответ, прежде чем переходить дальше.')
        else:
            is_correct, expected = check_answer(card, user_answer, question_data['direction'])
            adjust_mastery(card, is_correct)
            quiz_state['review'].append(
                {
                    'prompt': get_prompt(card, question_data['direction'])[0],
                    'expected': expected,
                    'user_answer': user_answer,
                    'is_correct': is_correct,
                    'direction': question_data['direction'],
                }
            )
            quiz_state['current_index'] += 1
            request.session['quiz_state'] = quiz_state
            if is_correct:
                messages.success(request, 'Верно! Карточка получает дополнительные очки освоения.')
            else:
                messages.error(request, f'Пока мимо. Правильный ответ: {expected}.')
            return redirect('study:quiz_play')

    prompt, expected = get_prompt(card, question_data['direction'])
    context = {
        'topic': topic,
        'card': card,
        'prompt': prompt,
        'expected': expected,
        'current_number': current_index + 1,
        'total_questions': len(questions),
        'direction': question_data['direction'],
    }
    return render(request, 'study/quiz_session.html', context)


def quiz_result_view(request, pk):
    session = get_object_or_404(StudySession.objects.select_related('topic'), pk=pk)
    return render(request, 'study/quiz_result.html', {'session': session})
