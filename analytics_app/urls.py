from django.urls import path 
from .views import admin_agents, admin_hubs, admin_operations, admin_shipments, agent_performance, reports, sla_report
from .views import dashboard
from .views import (
    dashboard,
    agent_performance,
    revenue_report,
    admin_operations
)
urlpatterns = [
    path('', dashboard),
    path(
        'agents/',
        agent_performance
    ),
    path(
        'revenue/',
        revenue_report
    ),
    path(
        'sla/',
        sla_report
    ),
    path(
        'admin-ops/',
        admin_operations,
        name='admin_operations'
    ),
    path(
        'reports/',
        reports,
        name='reports'
    ),
    path(
        'shipments/',
        admin_shipments,
        name='admin_shipments'
    ),
    path(
        'hubs/',
        admin_hubs,
        name='admin_hubs'
    ),path('agents/',
        admin_agents,
        name='admin_agents'
    ),
    

]