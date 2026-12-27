"""Bundled first-party apps and the short-code map for core models."""

CORE_MAPPING = {
    "p": "project.Project",
    "d": "dataset.Dataset",
    "s": "sample.Sample",
    "m": "measurement.Measurement",
    "c": "contributors.Contributor",
}


def portal_id_prefix(model_label):
    """Return the letter a model's portal IDs start with.

    ``CORE_MAPPING`` is the one place the letters are declared. The models' ``uuid``
    fields and the permalink routes read them from it.

    Args:
        model_label: The model as ``"app_label.ModelName"``, as ``CORE_MAPPING``
            names it.

    Returns:
        The single letter.

    Raises:
        ValueError: ``CORE_MAPPING`` has no letter for the model.
    """
    for letter, label in CORE_MAPPING.items():
        if label == model_label:
            return letter
    raise ValueError(f"{model_label} has no portal-ID letter in CORE_MAPPING")
