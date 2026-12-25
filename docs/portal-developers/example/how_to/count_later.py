from sediments.tasks import count_undated_samples


def count_undated_samples_later():
    """Hand the count to a worker and return at once."""
    return count_undated_samples.delay()
