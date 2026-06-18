from celery import shared_task


@shared_task
def generate_daily_report():

    return "Daily report generated"