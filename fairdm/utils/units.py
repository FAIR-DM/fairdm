"""Quantity formatting for the shared pint unit registry."""

from pint.delegates.formatter.plain import PrettyFormatter


class QuantityFormatter(PrettyFormatter):
    """A pint formatter that prints quantities with two decimals and unit symbols."""

    default_format = ".2f~P"

    def format_uncertainty(
        self,
        uncertainty,
        unc_spec: str = "",
        sort_func=None,
        **babel_kwds,
    ) -> str:
        """Format an uncertainty with spaces around the ``±`` sign."""
        unc_spec = unc_spec.replace("~", "")
        return format(uncertainty, unc_spec).replace("±", " ± ")

    def format_measurement(
        self,
        measurement,
        meas_spec="",
        sort_func=None,
        **babel_kwds,
    ) -> str:
        """Format a measurement without the surrounding parentheses."""
        result = super().format_measurement(
            measurement, meas_spec, sort_func, **babel_kwds
        )
        result = result.replace("(", "").replace(")", "")
        return result
