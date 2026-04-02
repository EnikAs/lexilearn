from django.core.management.base import BaseCommand

from study.models import Card, Topic

DEMO_TOPICS = [
    {
        'title': 'Travel English',
        'subject': 'english',
        'difficulty': 2,
        'learning_goal': (
            'Овладеть базовой лексикой для поездок и аэропорта.'
        ),
        'description': (
            'Подборка карточек для начинающих: транспорт, заселение в отель '
            'и базовые вопросы в пути.'
        ),
        'cards': [
            ('ticket', 'билет', 'The ticket is already on my phone.', 'Документ для поездки'),
            ('airport', 'аэропорт', 'We arrived at the airport early.', 'Место вылета'),
            ('hotel', 'отель', 'Our hotel is near the city center.', 'Место проживания'),
            ('passport', 'паспорт', 'Please show your passport.', 'Нужен на границе'),
            ('luggage', 'багаж', 'Her luggage is very heavy.', 'Чемоданы и сумки'),
            (
                'boarding pass',
                'посадочный талон',
                'The boarding pass is printed.',
                'Документ перед посадкой',
            ),
        ],
    },
    {
        'title': 'Biology Basics',
        'subject': 'biology',
        'difficulty': 3,
        'learning_goal': 'Повторить базовые термины школьной биологии.',
        'description': (
            'Ключевые понятия для мини-квизов: клетка, ткани, фотосинтез '
            'и уровни организации живого.'
        ),
        'cards': [
            ('cell', 'клетка', 'A cell is the basic unit of life.', 'Основа живого организма'),
            ('tissue', 'ткань', 'Muscle tissue helps us move.', 'Группа похожих клеток'),
            ('organ', 'орган', 'The heart is an organ.', 'Часть организма'),
            (
                'photosynthesis',
                'фотосинтез',
                'Plants use photosynthesis to make food.',
                'Процесс у растений',
            ),
            ('nucleus', 'ядро', 'The nucleus stores genetic information.', 'Центр клетки'),
            ('ecosystem', 'экосистема', 'A forest is an ecosystem.', 'Живое и неживое вместе'),
        ],
    },
]


class Command(BaseCommand):
    help = 'Наполняет проект демонстрационными темами и карточками.'

    def handle(self, *args, **options):
        for topic_data in DEMO_TOPICS:
            topic, created = Topic.objects.get_or_create(
                title=topic_data['title'],
                defaults={
                    'description': topic_data['description'],
                    'subject': topic_data['subject'],
                    'difficulty': topic_data['difficulty'],
                    'learning_goal': topic_data['learning_goal'],
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Создана тема: {topic.title}'))
            for term, translation, example_sentence, hint in topic_data['cards']:
                Card.objects.get_or_create(
                    topic=topic,
                    term=term,
                    defaults={
                        'translation': translation,
                        'example_sentence': example_sentence,
                        'hint': hint,
                    },
                )
        self.stdout.write(self.style.SUCCESS('Демонстрационные данные готовы.'))
