from fairdm.views.generic import FairDMHomeView


class FundedHomeView(FairDMHomeView):
    def get_hero(self):
        hero = super().get_hero()
        hero["eyebrow"] = "Funded by the German Research Foundation"
        return hero
