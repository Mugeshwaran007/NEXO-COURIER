from .state_machine import TRANSITIONS


def validate_transition(current_status, new_status):

    allowed = TRANSITIONS.get(
        current_status,
        []
    )

    if new_status not in allowed:

        raise ValueError(
            f"Invalid transition: "
            f"{current_status} -> {new_status}"
        )

    return True