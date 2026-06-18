from shipments.models import Parcel


def get_revenue_report():

    parcels = Parcel.objects.all()

    total = 0
    standard = 0
    express = 0
    overnight = 0

    for p in parcels:

        charge = float(p.charge)

        total += charge

        if p.service_type == "STANDARD":
            standard += charge

        elif p.service_type == "EXPRESS":
            express += charge

        elif p.service_type == "OVERNIGHT":
            overnight += charge

    return {
        "total_revenue": round(total, 2),
        "standard": round(standard, 2),
        "express": round(express, 2),
        "overnight": round(overnight, 2),
    }