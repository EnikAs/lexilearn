from django import forms
from django.core.exceptions import ValidationError

from .models import Card, Topic


class TopicForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = ['title', 'description', 'subject', 'difficulty', 'learning_goal']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'learning_goal': 'Например: уверенно переводить 15 базовых слов по теме.',
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        duplicate_exists = Topic.objects.exclude(pk=self.instance.pk).filter(
            title__iexact=title
        ).exists()
        if duplicate_exists:
            raise ValidationError('Тема с таким названием уже существует.')
        if len(title) < 4:
            raise ValidationError('Название темы должно содержать минимум 4 символа.')
        return title

    def clean_description(self):
        description = self.cleaned_data['description'].strip()
        if len(description) < 30:
            raise ValidationError('Опишите тему хотя бы в 30 символах.')
        return description


class CardForm(forms.ModelForm):
    class Meta:
        model = Card
        fields = [
            'topic',
            'term',
            'translation',
            'example_sentence',
            'hint',
            'image_url',
            'mastery',
        ]
        widgets = {
            'example_sentence': forms.TextInput(
                attrs={'placeholder': 'Например: The cat is sleeping on the sofa.'}
            ),
            'hint': forms.TextInput(
                attrs={'placeholder': 'Короткая подсказка без готового ответа'}
            ),
        }

    def clean_term(self):
        term = self.cleaned_data['term'].strip()
        if len(term) < 2:
            raise ValidationError('Термин должен содержать минимум 2 символа.')
        duplicate_query = Card.objects.exclude(pk=self.instance.pk).filter(
            topic=self.cleaned_data.get('topic'),
            term__iexact=term,
        )
        if duplicate_query.exists():
            raise ValidationError('В этой теме такая карточка уже есть.')
        return term

    def clean_translation(self):
        translation = self.cleaned_data['translation'].strip()
        if len(translation) < 2:
            raise ValidationError('Ответ должен содержать минимум 2 символа.')
        return translation

    def clean_example_sentence(self):
        example_sentence = self.cleaned_data['example_sentence'].strip()
        if example_sentence and len(example_sentence) < 12:
            raise ValidationError('Пример должен быть достаточно подробным — от 12 символов.')
        return example_sentence

    def clean(self):
        cleaned_data = super().clean()
        term = cleaned_data.get('term', '').lower()
        translation = cleaned_data.get('translation', '').lower()
        if term and translation and term == translation:
            raise ValidationError('Термин и ответ не должны полностью совпадать.')
        return cleaned_data


class QuizSetupForm(forms.Form):
    MODE_CHOICES = [
        ('to_translation', 'Показать термин → ввести перевод'),
        ('to_term', 'Показать перевод → ввести термин'),
        ('mixed', 'Смешанный режим'),
    ]

    topic = forms.ModelChoiceField(
        queryset=Topic.objects.all(),
        label='Тема',
        empty_label='Выберите тему',
    )
    questions_count = forms.IntegerField(
        label='Количество вопросов',
        min_value=3,
        max_value=10,
        initial=5,
    )
    mode = forms.ChoiceField(label='Режим', choices=MODE_CHOICES, initial='mixed')

    def clean(self):
        cleaned_data = super().clean()
        topic = cleaned_data.get('topic')
        questions_count = cleaned_data.get('questions_count')
        if topic and questions_count:
            cards_count = topic.cards.count()
            if cards_count < questions_count:
                raise ValidationError(
                    (
                        'Для этого теста не хватает карточек. '
                        f'Сейчас доступно: {cards_count}, запрошено: {questions_count}.'
                    )
                )
        return cleaned_data
