from django.shortcuts import render, redirect
from django.contrib import messages
from django.template.loader import render_to_string
from .forms import ContactForm
from .utils.email_resend import send_resend_email

def home_view(request):
    return render(request, 'portfolio/home.html')

def about_view(request):
    return render(request, 'portfolio/about.html')

def skills_view(request):
    skills = [
        'Python',
        'SQL',
        'Apache Spark',
        'Airflow',
        'Kafka',
        'ETL Pipelines',
        'Data Warehousing',
        'AWS/GCP',
    ]
    return render(request, 'portfolio/skills.html', {'skills': skills})

def projects_view(request):
    projects_data = [
        {
            'title': 'Real‑time Streaming Pipeline',
            'problem': 'E‑commerce platform suffered 4‑hour latency in inventory analytics, causing stockouts.',
            'tools': 'Kafka, PySpark, Cassandra, Docker, Grafana',
            'architecture': 'Kafka ingests clickstream/orders → Spark Structured Streaming for windowed aggregations → Sink to Cassandra → Real‑time dashboards.',
            'impact': 'Reduced latency to 8 seconds, improved inventory accuracy by 99.5%, saved $2.1M annually.',
            'diagram_icons': ['fa-brands fa-java', 'fa-brands fa-python', 'fa-solid fa-database']
        },
        {
            'title': 'Automated ETL for Cloud Data Warehouse',
            'problem': 'Manual ETL scripts failed frequently, data freshness >24h for sales reporting.',
            'tools': 'Airflow, dbt, BigQuery, AWS S3, Terraform',
            'architecture': 'Airflow DAGs orchestrate extraction from S3 → dbt transformations → load into BigQuery partitioned tables.',
            'impact': '99.9% SLA reliability, 2h data latency → 30 min, enabled real‑time pricing decisions.',
            'diagram_icons': ['fa-solid fa-cloud', 'fa-brands fa-python', 'fa-solid fa-chart-line']
        },
        {
            'title': 'Customer 360 Analytics Dashboard',
            'problem': 'CRM data siloed across 5 systems, no unified customer view for marketing.',
            'tools': 'Python, SQL, Tableau, Redshift, Fivetran',
            'architecture': 'ELT from APIs → Redshift → star schema modeling → Tableau dashboards with row‑level security.',
            'impact': 'Marketing ROI +32%, churn prediction accuracy 84%, 200+ business users adopted.',
            'diagram_icons': ['fa-solid fa-chart-simple', 'fa-brands fa-python', 'fa-solid fa-diagram-project']
        }
    ]
    return render(request, 'portfolio/projects.html', {'projects': projects_data})

def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            # prepare email data
            sender_name = form.cleaned_data.get('name')
            sender_email = form.cleaned_data.get('email')
            message_text = form.cleaned_data.get('message')

            # send email to site owner
            owner_email = 'nicholusmush@gmail.com'
            subject_owner = f'New contact from {sender_name or sender_email}'
            html_owner = render_to_string('portfolio/email_owner.html', {
                'name': sender_name,
                'email': sender_email,
                'message': message_text,
            })

            # send confirmation to sender
            subject_sender = 'Thanks — I received your message'
            html_sender = render_to_string('portfolio/email_sender.html', {
                'name': sender_name,
                'message': message_text,
            })

            try:
                send_resend_email(owner_email, subject_owner, html_owner)
            except Exception:
                # log could be added here; keep user informed but do not fail
                messages.warning(request, 'Message saved but failed to send notification to owner.')

            try:
                if sender_email:
                    send_resend_email(sender_email, subject_sender, html_sender)
            except Exception:
                messages.warning(request, 'Saved message but failed to send confirmation to you.')

            messages.success(request, 'Message sent! I will get back to you within 24 hours.')
            return redirect('portfolio:contact')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ContactForm()
    return render(request, 'portfolio/contact.html', {'form': form})