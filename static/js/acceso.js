// Evita el doble envío del acceso: deshabilita el botón al primer envío
// y lo restaura si la página se muestra de nuevo (recarga o botón «atrás»).
// Está en su archivo, y no en la plantilla, por la política de contenido (08-08, D1).
(function () {
    var form = document.getElementById('form-acceso');
    var boton = document.getElementById('btn-acceso');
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
