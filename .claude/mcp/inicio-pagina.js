// Guardia de página de Playwright MCP: se evalúa en cada página ANTES de los scripts de la aplicación (RDA-025).
// Solo existe en el navegador del agente. No cambia el código, las plantillas ni el sitio publicado.
//
// Hace dos cosas, y deja un aviso «[MG-GUARDIA]» en la consola (se lee con browser_console_messages):
//   1. Los enlaces que salen de la aplicación (WhatsApp, correo, teléfono, otros sitios) no se abren:
//      queda escrita la dirección que se habría abierto, que es lo que hay que comprobar.
//   2. A las pantallas sensibles (panel, respaldar, restaurar) no se entra con un clic: se entra con
//      browser_navigate, porque ahí el hook le pregunta al desarrollador.
(() => {
  if (window.__mgGuardia) return;
  Object.defineProperty(window, '__mgGuardia', { value: true });

  // Igual que RUTAS_SENSIBLES de .claude/hooks/limitar_playwright_a_local.py: se cambian juntas.
  const SENSIBLES = ['/base_datos/respaldar_bd', '/base_datos/restaurar_bd'];
  const esSensible = (ruta) => ruta === '/' || SENSIBLES.some((s) => ruta === s || ruta.startsWith(s + '/'));

  const aviso = (tipo, url) => console.warn('[MG-GUARDIA] ' + tipo + ' -> ' + url);
  const leer = (u) => {
    try { return new URL(String(u), document.baseURI); } catch (e) { return null; }
  };
  const esExterna = (u) => u.protocol !== 'about:' && u.protocol !== 'blob:' && u.origin !== location.origin;

  const frenar = (e) => {
    e.preventDefault();
    e.stopImmediatePropagation();
  };

  const abrirOriginal = window.open;
  window.open = function (url, ...resto) {
    const u = leer(url);
    if (!url || (u && !esExterna(u))) return abrirOriginal.call(window, url, ...resto);
    aviso('ventana externa, no abierta', u ? u.href : url);
    return { closed: false, opener: null, close() {}, focus() {}, blur() {}, location: { href: '' } };
  };

  const alHacerClic = (e) => {
    const a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    const u = leer(a.getAttribute('href'));
    if (!u || u.protocol === 'javascript:') return;
    if (esExterna(u)) {
      frenar(e);
      aviso('enlace externo, no abierto', u.href);
    } else if (esSensible(u.pathname) && !(u.pathname === location.pathname && u.hash)) {
      frenar(e);
      aviso('pantalla sensible, entra con browser_navigate', u.href);
    }
  };
  document.addEventListener('click', alHacerClic, true); // fase de captura: antes que la aplicación
  document.addEventListener('auxclick', alHacerClic, true); // clic del medio

  document.addEventListener('submit', (e) => {
    const f = e.target;
    const boton = e.submitter && e.submitter.hasAttribute('formaction') ? e.submitter.getAttribute('formaction') : null;
    const u = leer(boton || (f.getAttribute && f.getAttribute('action')) || location.href);
    if (!u) return;
    if (esExterna(u)) {
      frenar(e);
      aviso('formulario externo, no enviado', u.href);
      return;
    }
    // Sin «next», Django lleva al panel después del acceso, y el panel corre la mantención diaria.
    const next = f.elements && f.elements.namedItem('next');
    if (u.pathname === '/accounts/login/' && !(next && next.value)) {
      frenar(e);
      aviso('acceso sin next, no enviado: entra por', location.origin + '/accounts/login/?next=/pedidos/lista/');
    }
  }, true);
})();
