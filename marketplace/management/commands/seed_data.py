import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from marketplace.models import Service, ServiceAddon, Job, Proposal, Review, Order, Delivery, Notification, SavedService, SavedJob
from chat.models import Conversation, Message


class Command(BaseCommand):
    help = 'Seeds database with realistic demo accounts, services, jobs, orders, and reviews'

    def handle(self, *args, **options):
        self.stdout.write('Clearing existing records...')
        Message.objects.all().delete()
        Conversation.objects.all().delete()
        Notification.objects.all().delete()
        Delivery.objects.all().delete()
        Order.objects.all().delete()
        Review.objects.all().delete()
        Proposal.objects.all().delete()
        Job.objects.all().delete()
        ServiceAddon.objects.all().delete()
        Service.objects.all().delete()
        SavedService.objects.all().delete()
        SavedJob.objects.all().delete()
        User.objects.all().delete()

        self.stdout.write('Creating users...')
        # Admin / Superuser
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='admin123',
            name='Admin Master',
            roles=['admin', 'client', 'freelancer'],
            wallet_balance=10000.0,
            is_top_rated=True
        )

        # Clients
        client1 = User.objects.create_user(
            username='john_client',
            email='client1@test.com',
            password='123456',
            name='John Client',
            roles=['client', 'freelancer'],
            wallet_balance=5000.0,
            country='United States',
            phone='+1 555-0199',
            bio='Product Manager looking for elite talent to build high-growth web products.',
        )

        client2 = User.objects.create_user(
            username='alice_client',
            email='client2@test.com',
            password='123456',
            name='Alice Client',
            roles=['client', 'freelancer'],
            wallet_balance=4200.0,
            country='United Kingdom',
            phone='+44 20 7946 0991',
            bio='Founder at NextGen Studios. Hiring digital creators and engineers.',
        )

        # Freelancers
        dev = User.objects.create_user(
            username='pro_dev',
            email='dev@test.com',
            password='123456',
            name='Pro Dev',
            roles=['client', 'freelancer'],
            bio='Full-Stack Engineer with 7+ years building enterprise applications. Expert in Python, Django, React, and cloud deployment.',
            skills=['Python', 'Django', 'React', 'JavaScript', 'Tailwind', 'REST APIs'],
            education=['B.S. in Computer Science - MIT'],
            languages=['English (Fluent)', 'Spanish (Conversational)'],
            country='Germany',
            rating=5.0,
            completed_jobs=14,
            total_earnings=6400.0,
            wallet_balance=5200.0,
            is_top_rated=True,
            verification_status='verified',
            verification_document='https://linkedin.com/in/pro-dev',
            portfolio_items=[
                {'title': 'Cloud SaaS Portal', 'link': 'https://github.com/saas-demo', 'description': 'Full-stack multi-tenant platform with subscription billing.'},
                {'title': 'E-Commerce Marketplace', 'link': 'https://github.com/shop-demo', 'description': 'High-performance storefront with automated inventory.'}
            ]
        )

        designer = User.objects.create_user(
            username='anna_designer',
            email='design@test.com',
            password='123456',
            name='Anna Designer',
            roles=['client', 'freelancer'],
            bio='Award-winning UI/UX Designer & Brand Strategist. Crafting aesthetic, human-centric interfaces in Figma.',
            skills=['Figma', 'UI/UX Design', 'Wireframing', 'Prototyping', 'Design Systems', 'Illustrator'],
            education=['B.A. in Visual Arts - Royal Academy'],
            languages=['English (Native)', 'French (Fluent)'],
            country='France',
            rating=4.9,
            completed_jobs=22,
            total_earnings=5800.0,
            wallet_balance=3900.0,
            is_top_rated=True,
            verification_status='verified',
            verification_document='https://dribbble.com/anna-designer',
            portfolio_items=[
                {'title': 'Fintech Mobile Banking App', 'link': 'https://dribbble.com/shots/fintech-app', 'description': 'Modern neobank mobile interface with 40+ screens.'},
                {'title': 'SaaS Dashboard UI Kit', 'link': 'https://figma.com/@anna', 'description': 'Accessible design system with light and dark mode.'}
            ]
        )

        writer = User.objects.create_user(
            username='mike_writer',
            email='write@test.com',
            password='123456',
            name='Mike Writer',
            roles=['client', 'freelancer'],
            bio='SEO Specialist & Professional Copywriter. Published in TechCrunch, Forbes, and HackerNoon.',
            skills=['SEO Copywriting', 'Technical Writing', 'Blog Strategy', 'Proofreading', 'Translation'],
            education=['B.A. in English Literature - Oxford'],
            languages=['English (Native)', 'Spanish (Bilingual)'],
            country='Canada',
            rating=4.7,
            completed_jobs=11,
            total_earnings=2100.0,
            wallet_balance=2100.0,
            verification_status='verified'
        )

        self.stdout.write('Creating services (gigs)...')
        s1 = Service.objects.create(
            title='I will build a full-stack Django & modern web application',
            description='I will architect and develop a robust, responsive web application using Django, SQLite/PostgreSQL, and responsive UI. Deliverable includes clean code, database migrations, API endpoints, authentication, and deployment guidance.',
            price=300.0,
            delivery_time='7 Days',
            category='Programming & Tech',
            freelancer=dev,
            image='https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&q=80&w=800',
            tags=['Django', 'Python', 'Full-Stack', 'Web Development'],
            rating=5.0,
            reviews_count=2
        )
        ServiceAddon.objects.create(service=s1, title='Express 2-Day Delivery', price=75.0, description='Accelerate timeline to 2 days.')
        ServiceAddon.objects.create(service=s1, title='Complete SEO & Analytics Setup', price=50.0, description='Include meta tags and analytics integration.')

        s2 = Service.objects.create(
            title='I will build automated web scrapers and Python scripts',
            description='Need structured web data? I build fast, reliable web scraping scripts with BeautifulSoup, Playwright, or Selenium. Outputs formatted clean CSV, JSON, or direct database dumps.',
            price=60.0,
            delivery_time='2 Days',
            category='Programming & Tech',
            freelancer=dev,
            image='https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&q=80&w=800',
            tags=['Python', 'Web Scraping', 'Automation', 'Data Extraction'],
            rating=4.8,
            reviews_count=10
        )

        s3 = Service.objects.create(
            title='I will design modern minimalist UI/UX design in Figma',
            description='I create pixel-perfect, clean, and intuitive UI/UX designs for mobile apps and web platforms. You will receive an organized Figma file with auto-layout, interactive prototype, and design tokens.',
            price=150.0,
            delivery_time='4 Days',
            category='Graphics & Design',
            freelancer=designer,
            image='https://images.unsplash.com/photo-1626785774573-4b799315345d?auto=format&fit=crop&q=80&w=800',
            tags=['Figma', 'UI/UX', 'Mobile App', 'Website Design'],
            rating=5.0,
            reviews_count=15
        )
        ServiceAddon.objects.create(service=s3, title='Clickable Interactive Prototype', price=60.0, description='Fully linked Figma transitions and micro-interactions.')

        s4 = Service.objects.create(
            title='I will draw bespoke vector illustrations and icon sets',
            description='Transform your website or app with custom vector illustrations, character artwork, and cohesive icon packs tailored to your brand identity.',
            price=85.0,
            delivery_time='3 Days',
            category='Graphics & Design',
            freelancer=designer,
            image='https://images.unsplash.com/photo-1579783902614-a3fb3927b675?auto=format&fit=crop&q=80&w=800',
            tags=['Vector', 'Illustration', 'Graphic Design', 'Icons'],
            rating=4.9,
            reviews_count=6
        )

        s5 = Service.objects.create(
            title='I will write SEO-optimized technical articles and blogs',
            description='Engaging, high-ranking articles tailored to software engineering, tech startups, and digital innovation. Researched keywords, plagiarism-free, and formatted for immediate publishing.',
            price=40.0,
            delivery_time='1 Day',
            category='Writing & Translation',
            freelancer=writer,
            image='https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&q=80&w=800',
            tags=['SEO', 'Technical Writing', 'Copywriting', 'Blog'],
            rating=4.6,
            reviews_count=8
        )

        s6 = Service.objects.create(
            title='I will create dynamic 2D animated explainer videos',
            description='Turn complex products into simple, high-converting video stories. Includes script polish, professional voiceover sync, sound design, and 4K video export.',
            price=250.0,
            delivery_time='8 Days',
            category='Video & Animation',
            freelancer=designer,
            image='https://images.unsplash.com/photo-1550745165-9bc0b252726f?auto=format&fit=crop&q=80&w=800',
            tags=['Animation', 'Explainer Video', 'Motion Graphics', '2D'],
            rating=4.9,
            reviews_count=5
        )

        s7 = Service.objects.create(
            title='I will translate English to Spanish with cultural fluency',
            description='Accurate, natural human translations for websites, legal contracts, technical manuals, and marketing campaigns. No machine translation shortcuts.',
            price=20.0,
            delivery_time='1 Day',
            category='Writing & Translation',
            freelancer=writer,
            image='https://images.unsplash.com/photo-1455390582262-044cdead277a?auto=format&fit=crop&q=80&w=800',
            tags=['Spanish', 'English', 'Translation', 'Localization'],
            rating=5.0,
            reviews_count=18
        )

        s8 = Service.objects.create(
            title='I will professionally mix and master your music track',
            description='Release-ready analog warmth and modern loudness standards for Spotify, Apple Music, and streaming. High-end plugins, EQ carving, and dynamic control.',
            price=120.0,
            delivery_time='5 Days',
            category='Music & Audio',
            freelancer=dev,
            image='https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?auto=format&fit=crop&q=80&w=800',
            tags=['Mixing', 'Mastering', 'Audio Engineering', 'Music'],
            rating=4.7,
            reviews_count=12
        )

        self.stdout.write('Creating reviews...')
        Review.objects.create(
            service=s1,
            client=client1,
            client_name=client1.name,
            rating=5,
            comment='Outstanding developer! Built the entire backend and frontend ahead of schedule with remarkable code quality.'
        )
        Review.objects.create(
            service=s1,
            client=client2,
            client_name=client2.name,
            rating=5,
            comment='The application runs blazing fast and the architecture is spotless. Will definitely hire again.'
        )
        Review.objects.create(
            service=s3,
            client=client1,
            client_name=client1.name,
            rating=5,
            comment='Anna created an incredible Figma design system. Our users love the new UI.'
        )

        self.stdout.write('Creating jobs...')
        j1 = Job.objects.create(
            title='Full-Stack Engineer needed for Cloud Management Portal',
            description='We need an experienced developer to build a management dashboard featuring user roles, real-time analytics, and billing integrations. The candidate should be proficient in modern Python/Django or Node.',
            budget=1200.0,
            currency='USD',
            delivery_time='14 Days',
            category='Programming & Tech',
            skills=['Python', 'Django', 'React', 'Tailwind', 'REST APIs'],
            client=client1,
            status='open'
        )

        j2 = Job.objects.create(
            title='Complete Brand Identity and Mobile App UI/UX Redesign',
            description='Looking for a talented designer to revamp our consumer lifestyle mobile app. You will craft color palettes, typography guidelines, onboarding screens, and prototype in Figma.',
            budget=500.0,
            currency='USD',
            delivery_time='7 Days',
            category='Graphics & Design',
            skills=['Figma', 'UI/UX Design', 'Branding', 'Mobile App'],
            client=client2,
            status='open'
        )

        j3 = Job.objects.create(
            title='Technical Content Writer for Developer Documentation',
            description='Seeking a writer with solid engineering familiarity to write 5 developer guides and API usage tutorials. Clear explanations and runnable code snippets required.',
            budget=250.0,
            currency='USD',
            delivery_time='4 Days',
            category='Writing & Translation',
            skills=['Technical Writing', 'SEO', 'Developer Docs'],
            client=client1,
            status='open'
        )

        self.stdout.write('Creating proposals...')
        p1 = Proposal.objects.create(
            job=j1,
            freelancer=dev,
            title='Full-Stack Architecture & High-Performance Implementation',
            description='I have built similar cloud dashboards before. I will deliver modular architecture, high test coverage, and documentation.',
            bid_amount=1150.0,
            delivery_time='12 Days',
            cover_letter='Hi John, I read your requirements with great interest. Having developed enterprise platforms, I can build your portal with clean, maintainable code.',
            status='accepted'
        )

        p2 = Proposal.objects.create(
            job=j2,
            freelancer=designer,
            title='Modern Human-Centered Design System & UI Kit',
            description='I specialize in modern consumer apps with high engagement rates. Let us create a standout identity for NextGen.',
            bid_amount=480.0,
            delivery_time='6 Days',
            cover_letter='Hi Alice! I love the vision of your product. Check my portfolio for recent fintech and lifestyle designs.',
            status='pending'
        )

        self.stdout.write('Creating orders & escrow demo data...')
        # Completed Order
        o1 = Order.objects.create(
            client=client1,
            freelancer=dev,
            service=s1,
            price=300.0,
            currency='USD',
            escrow_amount=0.0,
            status='completed',
            delivery_time='7 Days',
            deadline=timezone.now() - timedelta(days=2),
            delivered_at=timezone.now() - timedelta(days=4)
        )
        Delivery.objects.create(
            order=o1,
            file='https://github.com/freelancehub/completed-demo',
            message='Here is the complete source code and deployment guide. Thank you for your partnership!'
        )

        # In-progress Order
        o2 = Order.objects.create(
            client=client2,
            freelancer=designer,
            service=s3,
            price=150.0,
            currency='USD',
            escrow_amount=150.0,
            status='in_progress',
            delivery_time='4 Days',
            deadline=timezone.now() + timedelta(days=3)
        )

        # Delivered Order (ready for acceptance or revision)
        o3 = Order.objects.create(
            client=client1,
            freelancer=designer,
            service=s4,
            price=85.0,
            currency='USD',
            escrow_amount=85.0,
            status='delivered',
            delivery_time='3 Days',
            delivered_at=timezone.now() - timedelta(hours=6),
            dispute_window_ends_at=timezone.now() + timedelta(hours=66)
        )
        Delivery.objects.create(
            order=o3,
            file='https://images.unsplash.com/photo-1579783902614-a3fb3927b675?auto=format&fit=crop&q=80&w=800',
            message='All custom vector SVGs and PNG assets are attached. Looking forward to your review!'
        )

        self.stdout.write('Creating chat conversation...')
        conv = Conversation.objects.create(
            last_message='Looking forward to starting work on the new dashboard project!',
            last_message_at=timezone.now()
        )
        conv.participants.add(client1, dev)

        Message.objects.create(
            conversation=conv,
            sender=client1,
            text='Hi Pro Dev! We reviewed your proposal and are excited to partner with you.',
            created_at=timezone.now() - timedelta(hours=2)
        )
        Message.objects.create(
            conversation=conv,
            sender=dev,
            text='Thank you John! I have reviewed the wireframes and will begin setup immediately.',
            created_at=timezone.now() - timedelta(hours=1)
        )
        Message.objects.create(
            conversation=conv,
            sender=dev,
            text='Looking forward to starting work on the new dashboard project!',
            created_at=timezone.now()
        )

        self.stdout.write('Creating notifications...')
        Notification.objects.create(
            recipient=dev,
            type='proposal_accepted',
            message='Your proposal for "Full-Stack Engineer needed for Cloud Management Portal" was accepted!',
            link=f'/jobs/{j1.id}/'
        )
        Notification.objects.create(
            recipient=client1,
            type='work_delivered',
            message='Freelancer delivered work for "I will draw bespoke vector illustrations and icon sets". Please review.',
            link='/dashboard/'
        )
        Notification.objects.create(
            recipient=designer,
            type='order_created',
            message='New order placed for "I will design modern minimalist UI/UX design in Figma". Funds held in escrow.',
            link='/dashboard/'
        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with all demo data!'))
        self.stdout.write('Accounts ready to login:')
        self.stdout.write('  Admin:       admin@test.com   / admin123')
        self.stdout.write('  Client 1:    client1@test.com / 123456')
        self.stdout.write('  Client 2:    client2@test.com / 123456')
        self.stdout.write('  Freelancer:  dev@test.com     / 123456')
        self.stdout.write('  Designer:    design@test.com  / 123456')
        self.stdout.write('  Writer:      write@test.com   / 123456')
