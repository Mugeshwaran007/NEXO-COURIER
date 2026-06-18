from delivery.models import DeliveryAssignment


def get_agent_performance():

    data = []

    assignments = DeliveryAssignment.objects.all()

    agents = set()

    for item in assignments:

        agents.add(item.agent)

    for agent in agents:

        total = DeliveryAssignment.objects.filter(
            agent=agent
        ).count()

        delivered = DeliveryAssignment.objects.filter(
            agent=agent,
            is_delivered=True
        ).count()

        failed = DeliveryAssignment.objects.filter(
            agent=agent,
            redelivery_required=True
        ).count()

        success_rate = 0

        if total > 0:

            success_rate = (
                delivered / total
            ) * 100

        data.append({

            "agent": str(agent),

            "total_deliveries": total,

            "successful": delivered,

            "failed": failed,

            "success_rate": round(
                success_rate,
                2
            )
        })

    return data