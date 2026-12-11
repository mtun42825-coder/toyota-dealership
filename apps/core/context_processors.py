from .models import DealershipSettings


def site_settings(request):
    return {"site_settings": DealershipSettings.current()}
