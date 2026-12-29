import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from diary.models import Meal, MealItem
from products.models import Product

User = get_user_model()

SHARES = (
    ('breakfast', 0.25),
    ('lunch', 0.35),
    ('dinner', 0.30),
    ('snack', 0.10),
)

GRAMS = [40, 60, 80, 100, 120, 150, 180, 200, 250]


class Command(BaseCommand):
    help = (
        'Заполняет дневник демо-пользователя за последние N дней: '
        'удаляет старые записи за эти дни и создаёт новые. '
        'По умолчанию — 30 дней.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=30)
        parser.add_argument('--email', default='demo@example.com')
        parser.add_argument('--seed', type=int, default=15)

    def handle(self, *args, **options):
        random.seed(options['seed'])
        days = options['days']

        user = User.objects.filter(email=options['email']).first()
        if user is None:
            self.stderr.write(
                f'Пользователь {options["email"]} не найден — сначала запусти seed_demo'
            )
            return

        products = list(Product.objects.filter(calories__gt=0))
        if not products:
            self.stderr.write('В базе нет продуктов — сначала запусти seed_demo')
            return

        profile = user.profile
        targets = profile.calculate_daily_targets() or {}
        target_cal = targets.get('calories') or 2000

        today = timezone.localdate()
        meals_created = items_created = 0

        for i in range(days):
            day = today - timedelta(days=i)
            Meal.objects.filter(profile=profile, date=day).delete()

            day_target = target_cal * random.uniform(0.85, 1.15)

            for meal_type, share in SHARES:
                if meal_type == 'snack' and random.random() < 0.3:
                    continue

                meal = Meal.objects.create(
                    profile=profile, date=day, meal_type=meal_type,
                )
                meals_created += 1

                goal = day_target * share * random.uniform(0.7, 1.0)
                total = 0

                for _ in range(12):
                    if total >= goal:
                        break
                    product = random.choice(products)
                    grams = random.choice(GRAMS)
                    item = MealItem.objects.create(
                        meal=meal, product=product, weight_grams=grams,
                    )
                    total += item.calories
                    items_created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Готово: {days} дн., {meals_created} приёмов пищи, {items_created} позиций'
        ))
