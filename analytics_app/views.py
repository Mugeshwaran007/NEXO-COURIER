from django.shortcuts import render

from shipments.models import Parcel
from delivery.models import DeliveryAssignment

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .services import get_agent_performance
from .revenue import get_revenue_report
from .sla import get_sla_report
from shipments.models import Parcel
from delivery.models import DeliveryAssignment
from hubs.models import Hub
from shipments.models import Parcel
from hubs.models import Hub
from delivery.models import DeliveryAssignment
@login_required
def admin_agents(request):

    assignments = DeliveryAssignment.objects.all()

    return render(
        request,
        'admin_agents.html',
        {
            'assignments': assignments
        }
    )
@login_required
def admin_hubs(request):

    hubs = Hub.objects.all()

    return render(
        request,
        'admin_hubs.html',
        {
            'hubs': hubs
        }
    )
@login_required
def admin_shipments(request):

    parcels = Parcel.objects.all()

    return render(
        request,
        'admin_shipments.html',
        {
            'parcels': parcels
        }
    )
@login_required
def reports(request):

    return render(
        request,
        'reports.html'
    )
@login_required
def admin_operations(request):

    context = {

        "total_parcels":
            Parcel.objects.count(),

        "total_hubs":
            Hub.objects.count(),

        "total_assignments":
            DeliveryAssignment.objects.count(),

    }

    return render(
        request,
        "admin_operations.html",
        context
    )
def sla_report(request):

    return JsonResponse(
        get_sla_report()
    )
def revenue_report(request):

    return JsonResponse(
        get_revenue_report()
    )
def agent_performance(request):

    return JsonResponse(
        get_agent_performance(),
        safe=False
    )
@login_required
def dashboard(request):

    total_parcels = Parcel.objects.count()

    delivered = DeliveryAssignment.objects.filter(
        is_delivered=True
    ).count()

    revenue = sum(
        parcel.charge
        for parcel in Parcel.objects.all()
    )

    context = {
        "total_parcels": total_parcels,
        "delivered": delivered,
        "revenue": revenue,
    }

    return render(
        request,
        "analytics_app/dashboard.html",
        context
    )