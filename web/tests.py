from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Profile
from diary.models import Meal, MealItem
from products.models import Product

User = get_user_model()


class WebViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='test@web.com', username='web', password='pass12345')
        self.client.force_login(self.user)

        self.profile = self.user.profile

        self.profile.weight = 80
        self.profile.height = 180
        self.profile.birth_date = date(2000, 1, 1)
        self.profile.gender = 'male'
        self.profile.activity = 'moderate'
        self.profile.goal = 'maintain'
        self.profile.save()

        self.product = Product.objects.create(
            name='Гречка', brand='', calories=100,
            proteins=10, fats=2, carbs=20
        )
        self.today = timezone.localdate()

    def _create_meal(self, meal_type):
        return Meal.objects.create(
            profile=self.profile,
            date=self.today,
            meal_type=meal_type,
        )

    def test_day_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('web:today'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_day_renders_summary_and_cards(self):
        response = self.client.get(
            reverse('web:day', kwargs={'date': self.today.isoformat()}),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Завтрак')
        self.assertContains(response, 'class="summary"')

    def test_create_meal_htmx_returns_day_block(self):
        response = self.client.post(
            reverse('web:create-meal', kwargs={
                'date': self.today.isoformat(),
                'meal_type': 'breakfast',
            }),
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Meal.objects.filter(profile=self.profile, meal_type='breakfast').exists()
        )
        self.assertContains(response, 'class="summary"')

    def test_add_product_updates_day(self):
        meal = self._create_meal('breakfast')
        response = self.client.post(
            reverse('web:add-product', kwargs={
                'meal_id': meal.id, 'pk': self.product.id}),
            {'weight_grams': 150},
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(response.status_code, 200)

        item = MealItem.objects.get(meal=meal)
        self.assertEqual(item.calories, 150)
        self.assertEqual(item.proteins, 15)
        self.assertContains(response, 'class="summary"')

    def test_delete_item_updates_day(self):
        meal = self._create_meal('lunch')
        item = MealItem.objects.create(meal=meal, product=self.product, weight_grams=100)

        response = self.client.post(
            reverse('web:delete-item', kwargs={'pk': item.pk}),
            HTTP_HX_REQUEST='true',
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(MealItem.objects.filter(pk=item.pk).exists())

    def test_cannot_add_to_foreign_meal(self):
        stranger = User.objects.create_user(
            email='stranger@test.com', username='stranger', password='pass12345'
        )
        foreign = Meal.objects.create(
            profile=stranger.profile, date=self.today, meal_type= 'diner',
        )

        response = self.client.post(
            reverse('web:add-product',
                    kwargs={
                        'meal_id':foreign.id,'pk':self.product.id}),
            {'weight_grams': 100},
        )
        self.assertEqual(response.status_code, 404)

    def test_product_search_page(self):
        response = self.client.get(reverse('web:product-search'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response,'Поиск продукта')

    def test_profile_page_shows_target(self):
        response = self.client.get(reverse('web:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response,'Твои цели')

class StatsViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='stats@test.com', username='stats', password='pass12345'
        )
        self.client.force_login(self.user)
        self.profile = self.user.profile
        self.profile.weight = 80
        self.profile.height = 180
        self.profile.birth_date = date(2000, 1, 1)
        self.profile.gender = 'male'
        self.profile.activity = 'moderate'
        self.profile.goal = 'maintain'
        self.profile.save()

        self.product = Product.objects.create(
            name='Гречка', brand='', calories=100, proteins=10, fats=2, carbs=20,
        )
        self.today = timezone.localdate()

    def _add_item(self, days_ago, weight=100, meal_type='breakfast'):
        day = self.today - timedelta(days=days_ago)
        meal, _ = Meal.objects.get_or_create(
            profile=self.profile, date=day, meal_type=meal_type,
        )
        return MealItem.objects.create(meal=meal, product=self.product, weight_grams=weight)

    def test_stats_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('web:stats'))
        self.assertEqual(response.status_code, 302)

    def test_stats_page_renders(self):
        self._add_item(0, 200)
        response = self.client.get(reverse('web:stats'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Статистика')

    def test_week_includes_last_7_days_only(self):
        self._add_item(0, 100)
        self._add_item(6, 100)
        self._add_item(7, 100)
        response = self.client.get(reverse('web:stats'), {'period': 'week'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['days'], 7)
        self.assertEqual(response.context['total']['calories'], 200)

    def test_month_uses_30_days(self):
        self._add_item(10, 100)
        self._add_item(29, 100)
        self._add_item(30, 100)
        response = self.client.get(reverse('web:stats'), {'period': 'month'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['days'], 30)
        self.assertEqual(response.context['total']['calories'], 200)

    def test_stats_excludes_other_users(self):
        other = User.objects.create_user(
            email='other@test.com', username='other', password='pass12345'
        )
        meal = Meal.objects.create(profile=other.profile, date=self.today, meal_type='lunch')
        MealItem.objects.create(meal=meal, product=self.product, weight_grams=100)

        self._add_item(0, 100)
        response = self.client.get(reverse('web:stats'))
        self.assertEqual(response.context['total']['calories'], 100)

    def test_stats_period_fallback(self):
        response = self.client.get(reverse('web:stats'), {'period': 'year'})
        self.assertEqual(response.context['period'], 'week')
