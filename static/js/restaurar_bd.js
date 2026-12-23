/* «Restaurar BD» (08-07, D7): nada se envía sin pasar por el diálogo.

   Se intercepta el `submit` del formulario y no solo el clic del botón: con Enter en el campo de la palabra,
   el navegador envía el formulario sin tocar el botón. Usa bloquearBoton y desbloquearBoton, de index.js. */
(function () {
    const formulario = document.getElementById('form-restaurar');
    const boton = document.getElementById('btn-alerta-restaurar');
    const dialogo = document.getElementById('dialogo-restaurar');
    if (!formulario || !boton || !dialogo) return;

    // requestSubmit() valida los campos y dispara el mismo `submit` que el Enter.
    boton.addEventListener('click', function () {
        formulario.requestSubmit();
    });

    formulario.addEventListener('submit', function (evento) {
        // Primero se detiene: si algo falla al abrir el diálogo, no se restaura.
        evento.preventDefault();
        if (!dialogo.open && !boton.disabled) dialogo.showModal();
    });

    // Escape lo cierra el propio navegador, sin enviar nada.
    document.getElementById('btn-cancelar-restaurar').addEventListener('click', function () {
        dialogo.close();
    });

    document.getElementById('btn-confirmar-restaurar').addEventListener('click', function () {
        dialogo.close();
        bloquearBoton(boton, 'Restaurando…');
        // submit() no dispara el evento, así que no vuelve a abrir el diálogo.
        formulario.submit();
    });

    // Al volver con «atrás» el navegador puede recuperar la página desde su caché.
    window.addEventListener('pageshow', function () {
        desbloquearBoton(boton);
    });
})();
