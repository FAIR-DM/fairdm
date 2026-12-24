from fairdm.core.dataset.models import Dataset
from fairdm.views.generic import FairDMHomeView


class HomeView(FairDMHomeView):
    latest_limit = 6
    people_limit = 12

    def get_latest_datasets(self):
        return (
            Dataset.objects.get_visible()
            .with_list_data()
            .filter(published=True)
            .order_by("-modified")[: self.latest_limit]
        )
