TRANSITIONS = {

    'BOOKED': [
        'PICKUP_SCHEDULED'
    ],

    'PICKUP_SCHEDULED': [
        'PICKED_UP'
    ],

    'PICKED_UP': [
        'IN_TRANSIT',
        'AT_HUB'
    ],

    'IN_TRANSIT': [
        'AT_HUB'
    ],

    'AT_HUB': [
        'IN_TRANSIT',
        'OUT_FOR_DELIVERY'
    ],

    'OUT_FOR_DELIVERY': [
        'DELIVERED',
        'FAILED_ATTEMPT'
    ],

    'FAILED_ATTEMPT': [
        'OUT_FOR_DELIVERY'
    ]
}