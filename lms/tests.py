from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase
from rest_framework import status

from .models import Course, Lesson, Subscription

CustomUser = get_user_model()


class LmsTests(APITestCase):

    def setUp(self):
        # Тестовые данные в базу
        self.owner = CustomUser.objects.create_user(
            email='owner@test.com', password='pass12345'
        )
        self.other = CustomUser.objects.create_user(
            email='other@test.com', password='pass12345'
        )
        self.moderator = CustomUser.objects.create_user(
            email='mod@test.com', password='pass12345'
        )
        self.moder_group = Group.objects.create(name='Moderators')
        self.moderator.groups.add(self.moder_group)

        self.course = Course.objects.create(
            name='Курс Python', owner=self.owner
        )
        self.lesson = Lesson.objects.create(
            name='Урок 1',
            course=self.course,
            owner=self.owner,
            video_link='https://youtube.com/watch?v=abc123'
        )

    # ---------- CRUD уроков ----------

    def test_create_lesson_valid(self):
        """Создание урока с корректной youtube-ссылкой."""
        self.client.force_authenticate(user=self.owner)
        url = '/api/lessons/'
        data = {
            'name': 'Урок 2',
            'course': self.course.id,
            'video_link': 'https://www.youtube.com/watch?v=xyz'
        }
        resp = self.client.post(url, data, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_create_lesson_invalid_link(self):
        """Ссылка не на youtube -> 400 + человекочитаемая ошибка."""
        self.client.force_authenticate(user=self.owner)
        url = '/api/lessons/'
        data = {
            'name': 'Урок 3',
            'course': self.course.id,
            'video_link': 'https://vimeo.com/123'
        }
        resp = self.client.post(url, data, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('youtube.com', resp.data['video_link'][0])

    def test_retrieve_lesson(self):
        self.client.force_authenticate(user=self.owner)
        resp = self.client.get(f'/api/lessons/{self.lesson.id}/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['name'], 'Урок 1')

    def test_update_lesson_owner(self):
        """Владелец может обновить."""
        self.client.force_authenticate(user=self.owner)
        resp = self.client.patch(
            f'/api/lessons/{self.lesson.id}/',
            {'name': 'Обновлённый'},
            format='json'
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_update_lesson_other_forbidden(self):
        """Не владелец и не модератор -> 403."""
        self.client.force_authenticate(user=self.other)
        resp = self.client.patch(
            f'/api/lessons/{self.lesson.id}/',
            {'name': 'Hack'},
            format='json'
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_lesson_owner(self):
        self.client.force_authenticate(user=self.owner)
        resp = self.client.delete(f'/api/lessons/{self.lesson.id}/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_lesson_moderator_forbidden(self):
        """Модератор НЕ может удалять чужой урок."""
        self.client.force_authenticate(user=self.moderator)
        resp = self.client.delete(f'/api/lessons/{self.lesson.id}/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_moderator_cannot_create_lesson(self):
        """Модератор не может создавать уроки."""
        self.client.force_authenticate(user=self.moderator)
        data = {'name': 'X', 'course': self.course.id}
        resp = self.client.post('/api/lessons/', data, format='json')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    # ---------- Пагинация ----------

    def test_lessons_pagination(self):
        """Проверяем работу пагинации."""
        for i in range(10):
            Lesson.objects.create(
                name=f'L{i}', course=self.course, owner=self.owner
            )
        self.client.force_authenticate(user=self.owner)
        resp = self.client.get('/api/lessons/?page_size=3')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data['results']), 3)
        self.assertIn('next', resp.data)

    def test_courses_pagination(self):
        for i in range(8):
            Course.objects.create(name=f'C{i}', owner=self.owner)
        self.client.force_authenticate(user=self.owner)
        resp = self.client.get('/api/courses/?page_size=4')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data['results']), 4)

    # ---------- Подписка ----------

    def test_subscription_create(self):
        """Подписка добавляется при отсутствии."""
        self.client.force_authenticate(user=self.other)
        resp = self.client.post(
            '/api/subscriptions/',
            {'course_id': self.course.id},
            format='json'
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['message'], 'Подписка добавлена')
        self.assertTrue(
            Subscription.objects.filter(user=self.other, course=self.course).exists()
        )

    def test_subscription_delete(self):
        """Повторный запрос удаляет подписку."""
        Subscription.objects.create(user=self.other, course=self.course)
        self.client.force_authenticate(user=self.other)
        resp = self.client.post(
            '/api/subscriptions/',
            {'course_id': self.course.id},
            format='json'
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['message'], 'Подписка удалена')
        self.assertFalse(
            Subscription.objects.filter(user=self.other, course=self.course).exists()
        )

    def test_subscription_unique_pair(self):
        """Уникальность пары user+course."""
        Subscription.objects.create(user=self.other, course=self.course)
        with self.assertRaises(Exception):
            Subscription.objects.create(user=self.other, course=self.course)

    def test_subscription_requires_auth(self):
        """Без авторизации -> 401."""
        resp = self.client.post('/api/subscriptions/', {'course_id': self.course.id})
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_is_subscribed_field(self):
        """Поле is_subscribed в ответе курса."""
        Subscription.objects.create(user=self.other, course=self.course)
        self.client.force_authenticate(user=self.other)
        resp = self.client.get(f'/api/courses/{self.course.id}/')
        self.assertTrue(resp.data['is_subscribed'])

        self.client.force_authenticate(user=self.owner)
        resp2 = self.client.get(f'/api/courses/{self.course.id}/')
        self.assertFalse(resp2.data['is_subscribed'])