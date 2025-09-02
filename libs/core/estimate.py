from libs.constants.time_unit import TimeUnit


def format_estimate(value: float, units: TimeUnit = TimeUnit.HOURS) -> str:
    value_normalized = f"{value:.0f}" if float(value).is_integer() else f"{value:.1f}"

    if value > 0:
        value_normalized = f"+{value_normalized}"

    match units:
        case TimeUnit.DAYS:
            return f"{value_normalized}d"
        case TimeUnit.HOURS:
            return f"{value_normalized}h"
        case _:
            return value_normalized
