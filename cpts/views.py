from django.shortcuts import render
from django.shortcuts import redirect


def home(request):

    awb = request.GET.get("awb")

    if awb:

        return redirect(
            f"/api/public-track/{awb}/"
        )

    return render(
        request,
        "home.html"
    )