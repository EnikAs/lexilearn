import random
from statistics import mean

from .models import StudySession


def normalize_answer(value):
    return ' '.join(value.lower().strip().split())


def choose_questions(topic, questions_count, mode):
    cards = list(topic.cards.order_by('mastery', 'term'))
    if len(cards) < questions_count:
        raise ValueError('Недостаточно карточек для выбранного количества вопросов.')
    focus_pool = cards[: max(questions_count * 2, questions_count)]
    if len(focus_pool) > questions_count:
        selected_cards = random.sample(focus_pool, questions_count)
    else:
        selected_cards = focus_pool
    selected_cards.sort(key=lambda card: (card.mastery, card.term.lower()))

    questions = []
    for index, card in enumerate(selected_cards):
        direction = mode
        if mode == 'mixed':
            direction = 'to_translation' if index % 2 == 0 else 'to_term'
        questions.append({'card_id': card.id, 'direction': direction})
    return questions


def get_prompt(card, direction):
    if direction == 'to_term':
        return card.translation, card.term
    return card.term, card.translation


def check_answer(card, user_answer, direction):
    _, expected = get_prompt(card, direction)
    return normalize_answer(user_answer) == normalize_answer(expected), expected


def build_badge(score, streak_bonus):
    if score >= 90 and streak_bonus >= 20:
        return 'Master Explorer'
    if score >= 80:
        return 'Fast Learner'
    if score >= 60:
        return 'Steady Climber'
    return 'First Step'


def adjust_mastery(card, is_correct):
    delta = 12 if is_correct else -8
    card.mastery = min(100, max(0, card.mastery + delta))
    card.save(update_fields=['mastery', 'updated_at'])


def finalize_session(topic, review_items):
    correct_answers = sum(1 for item in review_items if item['is_correct'])
    questions_count = len(review_items)
    accuracy = round((correct_answers / questions_count) * 100) if questions_count else 0

    best_streak = 0
    current_streak = 0
    for item in review_items:
        if item['is_correct']:
            current_streak += 1
            best_streak = max(best_streak, current_streak)
        else:
            current_streak = 0

    streak_bonus = min(best_streak * 5, 25)
    score = min(100, accuracy + streak_bonus)
    badge = build_badge(score, streak_bonus)
    return StudySession.objects.create(
        topic=topic,
        questions_count=questions_count,
        correct_answers=correct_answers,
        score=score,
        streak_bonus=streak_bonus,
        badge=badge,
        review=review_items,
    )


def collect_statistics(topics, sessions):
    total_cards = sum(topic.cards.count() for topic in topics)
    mastered_cards = sum(topic.cards.filter(mastery__gte=80).count() for topic in topics)
    average_score = round(mean([session.score for session in sessions]), 1) if sessions else 0
    total_sessions = len(sessions)
    return {
        'total_topics': len(topics),
        'total_cards': total_cards,
        'mastered_cards': mastered_cards,
        'average_score': average_score,
        'total_sessions': total_sessions,
    }
