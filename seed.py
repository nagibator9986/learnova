"""Seed Learnova with demo data.

Usage:
    python seed.py            # creates/refreshes demo data
    python seed.py --reset    # drops and recreates all tables first
"""

import sys
from datetime import timedelta
from decimal import Decimal

from app import create_app, db
from app.models import (
    User,
    UserRole,
    Category,
    Course,
    CourseLevel,
    Lesson,
    Enrollment,
    LessonProgress,
    Review,
)
from app.utils.helpers import slugify, ensure_unique_slug
from app.utils.time import utc_now


def seed():
    app = create_app()
    with app.app_context():
        if "--reset" in sys.argv:
            print("⚠️  Dropping all tables…")
            db.drop_all()
            db.create_all()

        # ===== Users =====
        if not User.query.filter_by(email="admin@learnova.edu").first():
            admin = User(
                email="admin@learnova.edu",
                full_name="Алина Адмиральская",
                role=UserRole.ADMIN.value,
                bio="Главный администратор платформы Learnova.",
            )
            admin.set_password("admin123")
            db.session.add(admin)

        instructors_data = [
            ("max.ivanov@learnova.edu", "Максим Иванов",
             "Senior frontend-разработчик, 10 лет опыта. Преподаёт React и TypeScript."),
            ("anna.levina@learnova.edu", "Анна Левина",
             "Product designer, ex-Yandex. Учит UI/UX и продуктовому мышлению."),
            ("dmitry.kim@learnova.edu", "Дмитрий Ким",
             "Data scientist, специалист по машинному обучению."),
            ("elena.fedorova@learnova.edu", "Елена Фёдорова",
             "Маркетолог и SMM-эксперт, автор курсов по digital-маркетингу."),
        ]
        for email, name, bio in instructors_data:
            if not User.query.filter_by(email=email).first():
                u = User(email=email, full_name=name, role=UserRole.INSTRUCTOR.value, bio=bio)
                u.set_password("password123")
                db.session.add(u)

        students_data = [
            ("alex.student@gmail.com", "Александр Смирнов"),
            ("maria.k@gmail.com", "Мария Кузнецова"),
            ("ivan.p@gmail.com", "Иван Петренко"),
            ("daria.l@gmail.com", "Дарья Лебедева"),
            ("nikita.s@gmail.com", "Никита Соколов"),
        ]
        for email, name in students_data:
            if not User.query.filter_by(email=email).first():
                s = User(email=email, full_name=name, role=UserRole.STUDENT.value)
                s.set_password("password123")
                db.session.add(s)

        db.session.commit()

        # ===== Categories =====
        categories_data = [
            ("Программирование", "💻", "Frontend, backend, мобильная разработка"),
            ("Дизайн", "🎨", "UI/UX, графический дизайн, типографика"),
            ("Маркетинг", "📈", "SMM, контент, реклама, аналитика"),
            ("Data Science", "🤖", "ML, аналитика данных, Python"),
            ("Бизнес", "💼", "Менеджмент, продукт, стартапы"),
            ("Языки", "🌍", "Английский, русский, испанский"),
            ("Фотография", "📸", "Композиция, обработка, портреты"),
            ("Личностный рост", "🌱", "Привычки, продуктивность, осознанность"),
        ]
        for name, icon, desc in categories_data:
            if not Category.query.filter_by(name=name).first():
                slug = ensure_unique_slug(Category, slugify(name))
                db.session.add(
                    Category(name=name, slug=slug, icon=icon, description=desc)
                )
        db.session.commit()

        # ===== Courses =====
        max_iv = User.query.filter_by(email="max.ivanov@learnova.edu").first()
        anna = User.query.filter_by(email="anna.levina@learnova.edu").first()
        dmitry = User.query.filter_by(email="dmitry.kim@learnova.edu").first()
        elena = User.query.filter_by(email="elena.fedorova@learnova.edu").first()

        cat_prog = Category.query.filter_by(slug="programmirovanie").first()
        cat_design = Category.query.filter_by(slug="dizayn").first()
        cat_ml = Category.query.filter_by(slug="data-science").first()
        cat_mkt = Category.query.filter_by(slug="marketing").first()

        courses_data = [
            {
                "title": "React с нуля: от компонентов до production",
                "instructor": max_iv, "category": cat_prog,
                "short": "Полный курс по React 18 — научитесь строить современные SPA с хуками, Context и роутингом.",
                "description": "<p>Этот курс — ваш проводник в мир React. Мы пройдём путь от первых компонентов до настоящего продакшен-приложения с роутингом, состоянием и API.</p><h3>Что внутри:</h3><ul><li>Основы JSX и компонентного подхода</li><li>Хуки: useState, useEffect, useContext, useReducer</li><li>React Router v6</li><li>Работа с API и асинхронные паттерны</li><li>Деплой приложения</li></ul>",
                "level": CourseLevel.BEGINNER.value,
                "price": Decimal("49900"), "published": True,
                "lessons": [
                    ("Введение и настройка окружения", "https://www.youtube.com/watch?v=dGcsHMXbSOA", 12, True),
                    ("Первый компонент: JSX и props", "", 18, False),
                    ("Состояние с useState", "", 22, False),
                    ("Эффекты с useEffect", "", 24, False),
                    ("Условный рендеринг и списки", "", 16, False),
                    ("Формы и контролируемые компоненты", "", 28, False),
                    ("React Router: навигация в SPA", "", 30, False),
                    ("Fetch API и асинхронные запросы", "", 26, False),
                    ("Context API: глобальное состояние", "", 24, False),
                    ("Деплой на Vercel", "", 14, False),
                ],
            },
            {
                "title": "UI/UX дизайн: думайте как продуктовый дизайнер",
                "instructor": anna, "category": cat_design,
                "short": "Освойте принципы UX-исследований, прототипирование в Figma и создание стройных интерфейсов.",
                "description": "<p>Курс построен вокруг практики. Вы спроектируете полноценное мобильное приложение от исследования до финального макета и научитесь обосновывать решения данными, а не вкусом.</p><h3>После курса вы сможете:</h3><ul><li>Проводить UX-исследования</li><li>Создавать персоны и user journey</li><li>Прототипировать в Figma</li><li>Применять принципы визуальной иерархии</li><li>Собрать сильное портфолио</li></ul>",
                "level": CourseLevel.INTERMEDIATE.value,
                "price": Decimal("39900"), "published": True,
                "lessons": [
                    ("Знакомство с UX", "", 15, True),
                    ("Исследование пользователей", "", 28, False),
                    ("Персоны и сценарии", "", 22, False),
                    ("Information architecture", "", 26, False),
                    ("Wireframing в Figma", "", 32, False),
                    ("Визуальная иерархия", "", 20, False),
                    ("Цвет и типографика", "", 24, False),
                    ("Компонентный подход", "", 30, False),
                    ("Прототипирование и анимация", "", 28, False),
                    ("Защита проекта в портфолио", "", 18, False),
                ],
            },
            {
                "title": "Машинное обучение для начинающих",
                "instructor": dmitry, "category": cat_ml,
                "short": "От математических основ до построения первой модели — без воды, только нужное.",
                "description": "<p>Начните путь в data science с прочного фундамента: вы освоите Python для ML, поймёте основные алгоритмы и обучите свою первую модель на реальных данных.</p>",
                "level": CourseLevel.BEGINNER.value,
                "price": Decimal("0"), "published": True,
                "lessons": [
                    ("Что такое ML?", "", 14, True),
                    ("Python для data science: numpy, pandas", "", 32, True),
                    ("Линейная регрессия с нуля", "", 28, False),
                    ("Классификация: логистическая регрессия", "", 26, False),
                    ("Деревья решений и случайный лес", "", 30, False),
                    ("Метрики качества моделей", "", 22, False),
                    ("Первый соревновательный проект", "", 40, False),
                ],
            },
            {
                "title": "Продвинутый TypeScript",
                "instructor": max_iv, "category": cat_prog,
                "short": "Generics, утилитные типы, type-level программирование и реальные паттерны.",
                "description": "<p>Курс для тех, кто уже знает TypeScript на базовом уровне и хочет довести владение языком до продвинутого. Никаких пересказов документации — только реальные кейсы.</p>",
                "level": CourseLevel.ADVANCED.value,
                "price": Decimal("59900"), "published": True,
                "lessons": [
                    ("Generics и зачем они нужны", "", 24, True),
                    ("Утилитные типы Pick, Omit, Partial", "", 20, False),
                    ("Conditional types", "", 28, False),
                    ("Mapped types", "", 26, False),
                    ("Type guards и narrowing", "", 22, False),
                    ("Декларации и d.ts файлы", "", 18, False),
                ],
            },
            {
                "title": "Digital-маркетинг 2026: full stack",
                "instructor": elena, "category": cat_mkt,
                "short": "SMM, контент-маркетинг, performance-реклама и аналитика — единая система роста.",
                "description": "<p>Полный курс по современному digital-маркетингу. Изучите воронки, метрики, инструменты и научитесь строить системные стратегии.</p>",
                "level": CourseLevel.INTERMEDIATE.value,
                "price": Decimal("44900"), "published": True,
                "lessons": [
                    ("Карта digital-каналов", "", 16, True),
                    ("Контент-маркетинг", "", 28, False),
                    ("SMM: стратегия и продакшен", "", 32, False),
                    ("Performance-реклама в Meta и Google", "", 36, False),
                    ("Email-маркетинг", "", 22, False),
                    ("Аналитика: GA4 и атрибуция", "", 30, False),
                ],
            },
            {
                "title": "Figma для разработчиков",
                "instructor": anna, "category": cat_design,
                "short": "Короткий практический курс — научитесь работать с дизайн-системами и не бояться макетов.",
                "description": "<p>Курс специально для разработчиков. Вы поймёте, как читать макеты, работать с компонентами и переменными в Figma и говорить на одном языке с дизайнерами.</p>",
                "level": CourseLevel.BEGINNER.value,
                "price": Decimal("0"), "published": True,
                "lessons": [
                    ("Интерфейс Figma за 10 минут", "", 10, True),
                    ("Auto Layout и frames", "", 18, False),
                    ("Компоненты и варианты", "", 22, False),
                    ("Переменные и токены", "", 20, False),
                    ("Экспорт ассетов и dev mode", "", 16, False),
                ],
            },
        ]

        for cd in courses_data:
            if Course.query.filter_by(title=cd["title"]).first():
                continue
            slug = ensure_unique_slug(Course, slugify(cd["title"]))
            course = Course(
                title=cd["title"],
                slug=slug,
                short_description=cd["short"],
                description=cd["description"],
                level=cd["level"],
                price=cd["price"],
                is_published=cd["published"],
                instructor_id=cd["instructor"].id,
                category_id=cd["category"].id if cd["category"] else None,
            )
            db.session.add(course)
            db.session.flush()
            for i, (title, video, mins, free) in enumerate(cd["lessons"], start=1):
                db.session.add(
                    Lesson(
                        course_id=course.id,
                        title=title,
                        description=f"Урок {i}: {title}",
                        content=f"<p>Материалы урока «{title}». Здесь обычно живёт конспект, ссылки на дополнительные ресурсы и упражнения.</p><ul><li>Прочитайте конспект</li><li>Просмотрите видео-урок</li><li>Выполните практическое задание</li></ul>",
                        video_url=video,
                        order=i,
                        duration_minutes=mins,
                        is_free_preview=free,
                    )
                )
        db.session.commit()

        # ===== Enrollments + progress + reviews =====
        students = User.query.filter_by(role=UserRole.STUDENT.value).all()
        all_courses = Course.query.filter_by(is_published=True).all()

        for student in students:
            for course in all_courses[: 3 + (student.id % 3)]:
                if Enrollment.query.filter_by(
                    user_id=student.id, course_id=course.id
                ).first():
                    continue
                enr = Enrollment(
                    user_id=student.id,
                    course_id=course.id,
                    enrolled_at=utc_now() - timedelta(days=(student.id * 3) % 30),
                )
                db.session.add(enr)
                db.session.flush()

                progress_count = max(1, (student.id + course.id) % (course.lesson_count + 1))
                for lesson in course.lessons[:progress_count]:
                    db.session.add(
                        LessonProgress(enrollment_id=enr.id, lesson_id=lesson.id)
                    )

                if progress_count >= 2 and not Review.query.filter_by(
                    user_id=student.id, course_id=course.id
                ).first():
                    rating = 5 if course.id % 3 != 0 else 4
                    comments = [
                        "Очень понятный курс, всё разложено по полочкам!",
                        "Преподаватель — огонь. Уже применяю знания на проекте.",
                        "Структура продуманная, материала много, рекомендую.",
                        "Прошёл за две недели — не жалею ни минуты.",
                        "Курс стоит своих денег. Подача отличная.",
                    ]
                    db.session.add(
                        Review(
                            user_id=student.id,
                            course_id=course.id,
                            rating=rating,
                            comment=comments[(student.id + course.id) % len(comments)],
                        )
                    )

        db.session.commit()

        print("✅ Seed completed!")
        print("\n📋 Test accounts:")
        print("  Admin:      admin@learnova.edu        / admin123")
        print("  Instructor: max.ivanov@learnova.edu   / password123")
        print("  Student:    alex.student@gmail.com    / password123")
        print("\n🚀 Run:  python run.py")


if __name__ == "__main__":
    seed()
