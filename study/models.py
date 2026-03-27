from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify


class Topic(models.Model):
    SUBJECT_CHOICES = [
        ('english', 'Английский язык'),
        ('biology', 'Биология'),
        ('physics', 'Физика'),
        ('geography', 'География'),
    ]

    title = models.CharField('Название', max_length=120, unique=True)
    slug = models.SlugField('Slug', max_length=140, unique=True)
    description = models.TextField('Описание')
    subject = models.CharField(
        'Предмет', max_length=20, choices=SUBJECT_CHOICES, default='english'
    )
    difficulty = models.PositiveSmallIntegerField(
        'Сложность',
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    learning_goal = models.CharField('Цель обучения', max_length=180)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        ordering = ['subject', 'title']
        verbose_name = 'Тема'
        verbose_name_plural = 'Темы'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        base_slug = slugify(self.title) or 'topic'
        candidate = base_slug
        counter = 1
        while Topic.objects.exclude(pk=self.pk).filter(slug=candidate).exists():
            candidate = f'{base_slug}-{counter}'
            counter += 1
        self.slug = candidate
        super().save(*args, **kwargs)

    @property
    def average_mastery(self):
        cards = list(self.cards.values_list('mastery', flat=True))
        if not cards:
            return 0
        return round(sum(cards) / len(cards))


class Card(models.Model):
    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name='cards',
        verbose_name='Тема',
    )
    term = models.CharField('Термин', max_length=120)
    translation = models.CharField('Перевод / ответ', max_length=120)
    example_sentence = models.CharField(
        'Пример использования',
        max_length=220,
        blank=True,
    )
    hint = models.CharField('Подсказка', max_length=160, blank=True)
    image_url = models.URLField('Ссылка на иллюстрацию', blank=True)
    mastery = models.PositiveSmallIntegerField(
        'Уровень освоения',
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        ordering = ['topic__title', 'term']
        constraints = [
            models.UniqueConstraint(
                fields=['topic', 'term'],
                name='unique_term_per_topic',
            )
        ]
        verbose_name = 'Карточка'
        verbose_name_plural = 'Карточки'

    def __str__(self):
        return f'{self.term} — {self.translation}'


class StudySession(models.Model):
    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name='sessions',
        verbose_name='Тема',
    )
    questions_count = models.PositiveSmallIntegerField('Количество вопросов')
    correct_answers = models.PositiveSmallIntegerField('Правильных ответов', default=0)
    score = models.PositiveSmallIntegerField(
        'Итоговый балл',
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    streak_bonus = models.PositiveSmallIntegerField('Бонус за серию', default=0)
    badge = models.CharField('Значок', max_length=40, blank=True)
    review = models.JSONField('Разбор попытки', default=list, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Сессия тренировки'
        verbose_name_plural = 'Сессии тренировки'

    def __str__(self):
        return f'{self.topic.title}: {self.score}%'

    @property
    def accuracy(self):
        if not self.questions_count:
            return 0
        return round((self.correct_answers / self.questions_count) * 100)
