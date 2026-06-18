def calculate_price(weight, service_type):

    base_price = 50

    if service_type == "STANDARD":
        multiplier = 1

    elif service_type == "EXPRESS":
        multiplier = 1.5

    elif service_type == "OVERNIGHT":
        multiplier = 2

    else:
        multiplier = 1

    return round(base_price + (float(weight) * 20 * multiplier), 2)