"""Páginas de error (404 y 500), robots.txt (07-01) y favicon.ico (08-06)."""
from django.contrib.auth.decorators import login_not_required
from django.http import HttpResponse, HttpResponseRedirect, HttpResponseServerError
from django.shortcuts import render
from django.template.loader import render_to_string
from django.templatetags.static import static
from django.views.decorators.http import require_safe


# ==========================================
# GESTIÓN DE ERRORES HTTP
# ==========================================

def error_404(request, exception):
    return render(request, '404.html', status=404)


def error_500(request):
    # Sin la petición (15-09): con ella, los procesadores de contexto y el menú leen la sesión y la base, que
    # pueden ser justamente lo que falló, y en vez de esta página saldría el error en texto plano.
    return HttpResponseServerError(render_to_string('500.html'))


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
