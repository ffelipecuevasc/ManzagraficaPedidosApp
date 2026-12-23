"""Páginas de error (404 y 500), robots.txt (07-01) y favicon.ico (08-06)."""
from django.contrib.auth.decorators import login_not_required
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.templatetags.static import static
from django.views.decorators.http import require_safe


# ==========================================
# GESTIÓN DE ERRORES HTTP
# ==========================================

def error_404(request, exception):
    return render(request, '404.html', status=404)


def error_500(request):
    return render(request, '500.html', status=500)


@login_not_required
@require_safe
def robots_txt(request):
    """Pide a los buscadores no indexar la app. Es pública y no renderiza plantillas."""
    return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain; charset=utf-8")


@login_not_required
@require_safe
def favicon_ico(request):
    """Redirige al ícono SVG: hay navegadores que piden /favicon.ico aunque la página declare otro."""
    return HttpResponseRedirect(static('img/favicon.svg'))
