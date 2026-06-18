from django.urls import path
from django.urls import path
from .views import my_shipments, redelivery, waybill_detail
from .views import shipment_detail
from .views import redelivery
from .views import (
    my_shipments,
    shipment_detail,
    redelivery
)
from .views import (
    book_parcel,
    booking_success
)

urlpatterns = [

    path(
        'book-parcel/',
        book_parcel,
        name='book_parcel'
    ),

    path(
        'booking-success/<str:awb>/',
        booking_success,
        name='booking_success'
    ),
    path(
        'shipments/',
        my_shipments,
        name='my_shipments'
    ),
    path(
        'shipments/<str:awb>/',
        shipment_detail,
        name='shipment_detail'
    ),
    path(
        'shipments/<str:awb>/redelivery/',
        redelivery,
        name='redelivery'
    ),
    path(
        'shipments/<str:awb>/',
        shipment_detail,
        name='shipment_detail'
    ),

    path(
        'shipments/<str:awb>/redelivery/',
        redelivery,
        name='redelivery'
    ),
    path(
        'shipments/<str:awb>/waybill/',
        waybill_detail,
        name='waybill_detail'
    ),
]