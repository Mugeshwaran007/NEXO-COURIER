from delivery.models import DeliveryAssignment


def get_sla_report():

    total = DeliveryAssignment.objects.count()

    delivered = DeliveryAssignment.objects.filter(
        is_delivered=True
    ).count()

    pending = total - delivered

    success_rate = 0

    if total > 0:
        success_rate = (
            delivered / total
        ) * 100

    return {
        "total_assignments": total,
        "delivered": delivered,
        "pending": pending,
        "success_rate": round(success_rate, 2)
    }