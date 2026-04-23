from django.views.generic import TemplateView

class HomePageView(TemplateView):
    template_name = 'core/home.html'
class HelpPageView(TemplateView):
    template_name = 'core/help.html'