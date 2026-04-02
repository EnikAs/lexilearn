from django.test import TestCase
from django.urls import reverse

from .forms import CardForm, QuizSetupForm
from .models import Card, Topic


class TopicViewsTests(TestCase):
    def setUp(self):
        self.topic = Topic.objects.create(
            title='Travel English',
            description='A compact topic with travel vocabulary for beginner students.',
            subject='english',
            difficulty=2,
            learning_goal='Recognize and translate key travel words.',
        )
        Card.objects.create(topic=self.topic, term='ticket', translation='билет')
        Card.objects.create(topic=self.topic, term='airport', translation='аэропорт')
        Card.objects.create(topic=self.topic, term='hotel', translation='отель')

    def test_topic_list_page_opens(self):
        response = self.client.get(reverse('study:topic_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Travel English')

    def test_quiz_form_rejects_too_many_questions(self):
        form = QuizSetupForm(
            data={'topic': self.topic.pk, 'questions_count': 5, 'mode': 'mixed'}
        )
        self.assertFalse(form.is_valid())
        self.assertIn('не хватает карточек', form.non_field_errors()[0])

    def test_card_form_rejects_equal_values(self):
        form = CardForm(
            data={
                'topic': self.topic.pk,
                'term': 'train',
                'translation': 'train',
                'example_sentence': 'The train arrives at seven.',
                'hint': 'transport',
                'image_url': '',
                'mastery': 10,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('не должны полностью совпадать', form.non_field_errors()[0])
