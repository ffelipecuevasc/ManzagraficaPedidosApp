// Evita el doble envío del pedido al crear y al editar (00-07, patrón de la 00-06 en el acceso).
// Va atado a submit y no a click: si la validación nativa impide el envío, el botón sigue activo.
// Está en su archivo, y no en la plantilla, por la política de contenido (08-08, D1).
(function () {
    var form = document.getElementById('pedidoForm');
    var boton = document.getElementById('btn-confirmar-pedido');
    if (!form || !boton) return;

    function mostrar(procesando) {
        boton.disabled = procesando;
        boton.setAttribute('aria-busy', procesando ? 'true' : 'false');
        boton.querySelectorAll('[data-texto-normal],[data-icono-normal]').forEach(function (el) {
            el.classList.toggle('hidden', procesando);
        });
        boton.querySelectorAll('[data-texto-procesando],[data-icono-procesando]').forEach(function (el) {
            el.classList.toggle('hidden', !procesando);
        });
    }

    form.addEventListener('submit', function (evento) {
        if (boton.disabled) {
            evento.preventDefault();
            return;
        }
        mostrar(true);
    });

    // pageshow se dispara también cuando el navegador recupera la página desde su caché («atrás»).
    window.addEventListener('pageshow', function () {
        mostrar(false);
    });
})();
