# views.py

import csv
from django.shortcuts import render
from django.utils.timezone import now
from .models import Deceased, SearchLog, Graveyard, Activity
from django.db.models import Count
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required, permission_required


def dashboard(request):
    total_deceased = Deceased.objects.count()
    total_activities = Activity.objects.count()
    recent_searches = SearchLog.objects.order_by('-timestamp')[:5]

    return render(request, 'records/dashboard.html', {
        'total_deceased': total_deceased,
        'total_activities': total_activities,
        'recent_searches': recent_searches
    })

@login_required
@permission_required('records.add_deceased', raise_exception=True)
def upload_csv(request):
    if request.method == 'POST':
        csv_file = request.FILES['file']
        decoded = csv_file.read().decode('utf-8').splitlines()
        reader = csv.DictReader(decoded)
        for row in reader:
            graveyard, _ = Graveyard.objects.get_or_create(
                name=row['graveyard_name'],
                number=row['graveyard_number']
            )
            Deceased.objects.create(
                name=row['name'],
                cause_of_death=row['cause_of_death'],
                date_of_death=row['date_of_death'],
                graveyard=graveyard
            )
        return render(request, 'records/upload.html', {'success': True})
    return render(request, 'records/upload.html')

def search_deceased(request):
    query = request.GET.get('name', '')
    results = Deceased.objects.filter(name__icontains=query)
    SearchLog.objects.create(query=query, result_count=results.count())

    paginator = Paginator(results, 10)  # 10 results per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'search_results.html', {'page_obj': page_obj, 'query': query})

def log_activity(request):
    if request.method == 'POST':
        deceased_id = request.POST['deceased_id']
        activity_type = request.POST['activity_type']
        activity_date = request.POST['activity_date']
        Activity.objects.create(
            deceased_id=deceased_id,
            activity_type=activity_type,
            activity_date=activity_date
        )
    return render(request, 'log_activity.html')


@login_required
@permission_required('records.view_searchlog', raise_exception=True)
def analytics_view(request):
    logs = SearchLog.objects.filter(timestamp__year=now().year)
    summary = logs.values('query').annotate(total=Count('id')).order_by('-total')[:10]

    labels = [item['query'] for item in summary]
    data = [item['total'] for item in summary]

    return render(request, 'records/analytics.html', {
        'labels': labels,
        'data': data,
        'summary': summary
    })

def export_search_logs(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="search_logs.csv"'

    writer = csv.writer(response)
    writer.writerow(['Query', 'Result Count', 'Timestamp'])

    logs = SearchLog.objects.all().order_by('-timestamp')
    for log in logs:
        writer.writerow([log.query, log.result_count, log.timestamp])

    return response

