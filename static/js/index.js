/* =========================================
   ÍCONOS (08-06, D8)
   =========================================
   El dibujo sale de <template id="iconos-js"> de base.html, que lo arma la etiqueta {% icono %}.
   Devuelve el HTML del <span>; si la página no trae la plantilla o ese ícono, un texto vacío. */
function iconoHtml(nombre, clases) {
    const plantilla = document.getElementById('iconos-js');
    const original = plantilla && plantilla.content.querySelector(`[data-icono="${nombre}"]`);
    if (!original) return '';
    const copia = original.cloneNode(true);
    if (clases) copia.classList.add(...clases.split(' '));
    return copia.outerHTML;
}

/* =========================================
   ACCIONES DE LOS BOTONES (08-08, D2)
   =========================================
   La política de contenido no deja correr código escrito en el HTML (`onclick`): el botón declara
   `data-accion` y la escucha vive aquí. Va en el documento, así no depende de que el resto de la
   inicialización termine bien. */
const ACCIONES = {
    imprimir: () => window.print(),
    recargar: () => window.location.reload(),
};

document.addEventListener('click', function (evento) {
    const boton = evento.target.closest('[data-accion]');
    const accion = boton && ACCIONES[boton.dataset.accion];
    if (accion) accion();
});

/* =========================================
   1. INICIALIZACIÓN GLOBAL (Se ejecuta al cargar)
   ========================================= */
document.addEventListener('DOMContentLoaded', function () {
    // A. Gestión del Modo Oscuro
    initThemeToggle();

    // A2. Menú lateral: el botón del celular y los acordeones. Antes que las librerías, para que la
    // navegación responda aunque una de ellas falle.
    initMenuLateral();
    initSidebarAccordions();

    // B. Inicializar Plugins
    initPlugins();

    // B2. Bloqueo del botón al enviar (03-04): evita el doble envío en los formularios de escritura
    initBloqueoEnvio();

    // C. Formulario Pedidos / Cotizaciones
    // (Usamos el mismo ID 'pedidoForm' para ambos casos para reutilizar lógica)
    if (document.getElementById('pedidoForm')) {
        initPedidoForm();
        initProductManager();
    }

    // D. Ordenamiento Tablas
    if (document.querySelector('button.sortable')) {
        initTableSorting();
    }

    // F. Modales de Detalle
    if (document.getElementById('modal-confirmacion')) {
        initDetailModals();
    }

    // H. Lógica de Pago Inicial (Conversión o Nuevo Pedido)
    if (document.getElementById('valor_abonado') || document.getElementById('id_valor_abonado')) {
        initConversionLogic();
    }
});

/* =========================================
   2. FUNCIONES DE TEMA (MODO OSCURO)
   ========================================= */
function initThemeToggle() {
    const themeToggleBtn = document.getElementById('theme-toggle');
    const htmlElement = document.documentElement;

    const isDark = localStorage.getItem('color-theme') === 'dark' ||
        (!('color-theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches);

    if (isDark) {
        htmlElement.classList.add('dark');
    } else {
        htmlElement.classList.remove('dark');
    }

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', function () {
            if (htmlElement.classList.contains('dark')) {
                htmlElement.classList.remove('dark');
                localStorage.setItem('color-theme', 'light');
            } else {
                htmlElement.classList.add('dark');
                localStorage.setItem('color-theme', 'dark');
            }

            if (hayQueActivar('.summernote-editor', 'summernote')) {
                $('.summernote-editor').summernote('destroy');
                initPlugins();
            }
        });
    }
}

/* =========================================
   3. CONFIGURACIÓN DE PLUGINS (JQUERY)
   ========================================= */
// Solo los formularios cargan jQuery y sus librerías (08-07, D9). Si una pantalla tiene el campo y le falta la
// librería, se avisa en la consola y el resto de la página sigue funcionando con el campo normal.
function hayQueActivar(selector, libreria) {
    if (!document.querySelector(selector)) return false;
    if (window.jQuery && window.jQuery.fn[libreria]) return true;
    console.error(`Falta la librería ${libreria} en esta página: revisa el bloque «librerias» de la plantilla.`);
    return false;
}

function initPlugins() {
    if (hayQueActivar('.select2', 'select2')) {
        $('.select2').select2({
            width: '100%',
            placeholder: "Seleccione una opción...",
            allowClear: true,
            language: {
                noResults: function () {
                    return "No se encontraron resultados";
                }
            }
        });
        // El buscador tapa la lista original: el error del campo se une al control que recibe el foco (15-09).
        $('.select2[aria-describedby]').each(function () {
            enlazarConSuError(this, $(this).next('.select2-container').find('.select2-selection')[0]);
        });
    }

    if (hayQueActivar('.summernote-editor', 'summernote')) {
        let isDark = document.documentElement.classList.contains('dark');

        // Sin el cuadro de ayuda (08-08, D5): la barra no lo ofrece y armarlo escribe 28 atributos
        // `style` como texto, que la política de contenido bloquea.
        const modulos = $.extend({}, $.summernote.options.modules);
        delete modulos.helpDialog;

        $('.summernote-editor').summernote({
            modules: modulos,
            lang: 'es-ES',
            placeholder: 'Escribe aquí las especificaciones (Solo texto, no imágenes)...',
            tabsize: 2,
            height: 200,
            disableDragAndDrop: true,
            toolbar: [
                ['style', ['bold', 'italic', 'clear']],
                ['para', ['ul', 'ol']]
            ],
            callbacks: {
                onInit: function () {
                    if (isDark) {
                        $('.note-editable').css({'background-color': '#262626', 'color': 'white'});
                        $('.note-editor').css({'border-color': '#404040'});
                    }
                },
                onImageUpload: function (files) {
                    showGlobalAlert(
                        'No se permiten imágenes aquí',
                        'Para mantener el sistema rápido, por favor sube las imágenes en el campo <strong>"Imagen de Referencia"</strong> o envíalas por correo/WhatsApp.'
                    );
                },
                onPaste: function (e) {
                    var bufferText = ((e.originalEvent || e).clipboardData || window.clipboardData).getData('text/plain');
                    if (bufferText) {
                        e.preventDefault();
                        setTimeout(function () {
                            document.execCommand('insertText', false, bufferText);
                        }, 10);
                    } else {
                        e.preventDefault();
                        showGlobalAlert(
                            'Pegado de imágenes bloqueado',
                            'El editor solo acepta texto. <br><br>Si intentas pegar una imagen, por favor usa el campo <strong>"Imagen de Referencia"</strong>.'
                        );
                    }
                }
            }
        });
        // El área donde se escribe no es el <textarea>: recibe su nombre y su error (15-09).
        $('.summernote-editor').each(function () {
            const area = $(this).next('.note-editor').find('.note-editable')[0];
            if (!area) return;
            const etiqueta = this.id && document.querySelector(`label[for="${this.id}"]`);
            if (etiqueta) area.setAttribute('aria-label', etiqueta.textContent.trim());
            enlazarConSuError(this, area);
        });
    }
}

// Copia al control visible lo que une el campo original con su mensaje de error.
function enlazarConSuError(campo, control) {
    if (!control) return;
    ['aria-describedby', 'aria-invalid'].forEach(atributo => {
        const valor = campo.getAttribute(atributo);
        if (valor) control.setAttribute(atributo, valor);
    });
}

/* =========================================
   4. LÓGICA DEL FORMULARIO (PEDIDOS Y COTIZACIONES)
   ========================================= */
function initPedidoForm() {
    const $selectCliente = $('#id_cliente');

    const sectionProductos = document.getElementById('section-productos');
    const sectionDetalles = document.getElementById('section-detalles-pedido');
    // Paso 4 del pedido (14-06): pago inicial al crear, pagos en solo lectura al editar. No existe en cotizaciones.
    const sectionPago = document.getElementById('section-pago-pedido');
    const tituloTabla = document.getElementById('titulo-tabla-items');

    const sectionBuscar = document.getElementById('section-buscar-cliente');
    const sectionCrear = document.getElementById('section-crear-cliente');
    const btnToggleCrear = document.getElementById('btn-toggle-crear');
    const btnCancelarCrear = document.getElementById('btn-cancelar-crear');
    const btnGuardarApi = document.getElementById('btn-guardar-cliente-api');

    function checkClienteSeleccionado() {
        const clienteId = $selectCliente.val();

        // DETECCIÓN DE CONTEXTO: ¿Es Cotización o Pedido?
        // Si existe el campo "validez" (propio de cotización), cambiamos el texto.
        const isCotizacion = document.querySelector('[name="validez"]');
        const tipoDoc = isCotizacion ? "Cotización" : "Pedido";

        if (clienteId) {
            const nombreCliente = $("#id_cliente option:selected").text().trim();

            // Texto dinámico según el tipo de documento
            if (tituloTabla) {
                tituloTabla.innerHTML = `
                    ${iconoHtml('list-alt-outline', 'text-primary text-base mr-2')}
                    Productos en ${tipoDoc} para: <span class="text-primary font-bold ml-1">${nombreCliente}</span>
                `;
            }

            abrirPaso(sectionProductos, 50);
            abrirPaso(sectionDetalles, 300);
            abrirPaso(sectionPago, 500);
        } else {
            [sectionProductos, sectionDetalles, sectionPago].forEach(cerrarPaso);
        }
        // El botón principal del pedido vive fuera de los pasos (15-09): aparece con el cliente.
        document.querySelectorAll('[data-paso-accion]').forEach(el => el.classList.toggle('hidden', !clienteId));
    }

    // Un paso con `data-paso-cuerpo` (pedido, 15-09) siempre muestra su título: se abre y se cierra su cuerpo, y
    // la frase `data-paso-pendiente` ocupa su lugar. Sin esa marca (cotizaciones), se oculta la sección entera.
    function partesDelPaso(seccion) {
        const cuerpo = seccion.querySelectorAll('[data-paso-cuerpo]');
        return cuerpo.length ? Array.from(cuerpo) : [seccion];
    }

    function avisarPasoPendiente(seccion, pendiente) {
        seccion.querySelector('[data-paso-pendiente]')?.classList.toggle('hidden', !pendiente);
    }

    function abrirPaso(seccion, espera) {
        if (!seccion) return;
        avisarPasoPendiente(seccion, false);
        partesDelPaso(seccion).forEach(parte => {
            parte.classList.remove('hidden');
            setTimeout(() => parte.classList.remove('opacity-0'), espera);
        });
    }

    function cerrarPaso(seccion) {
        if (!seccion) return;
        partesDelPaso(seccion).forEach(parte => {
            parte.classList.add('opacity-0');
            setTimeout(() => {
                parte.classList.add('hidden');
                avisarPasoPendiente(seccion, true);
            }, 500);
        });
    }

    $selectCliente.on('change', checkClienteSeleccionado);
    checkClienteSeleccionado();

    if (btnToggleCrear) {
        btnToggleCrear.addEventListener('click', () => {
            sectionBuscar.classList.add('hidden');
            sectionCrear.classList.remove('hidden');
        });
    }

    if (btnCancelarCrear) {
        btnCancelarCrear.addEventListener('click', () => {
            sectionCrear.classList.add('hidden');
            sectionBuscar.classList.remove('hidden');
            document.getElementById('cliente-api-error').classList.add('hidden');
        });
    }

    if (btnGuardarApi) {
        btnGuardarApi.addEventListener('click', function () {
            const nombre = document.getElementById('new_client_nombre').value;
            const rutInput = document.getElementById('new_client_rut');
            const rut = rutInput ? rutInput.value.trim() : '';
            const telefono = document.getElementById('new_client_telefono').value;
            const email = document.getElementById('new_client_email').value;

            // Solo ayuda: la validación del RUT (formato, dígito verificador, provisorio) la hace
            // el servidor (14-04). Aquí se avisa antes de enviar si falta algo obligatorio.
            if (!nombre || !rut || !telefono) {
                const errorDiv = document.getElementById('cliente-api-error');
                errorDiv.innerText = 'Nombre, RUT y Teléfono son obligatorios';
                errorDiv.classList.remove('hidden');
                return;
            }

            const originalText = btnGuardarApi.innerHTML;
            btnGuardarApi.disabled = true;
            btnGuardarApi.innerHTML = iconoHtml('refresh-outline', 'animate-spin text-sm mr-2') + ' Guardando...';

            const apiUrl = btnGuardarApi.getAttribute('data-url');
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

            fetch(apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': csrfToken
                },
                body: new URLSearchParams({'nombre': nombre, 'rut': rut, 'telefono': telefono, 'email': email})
            })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        const newOption = new Option(data.nombre, data.id, true, true);
                        $selectCliente.append(newOption).trigger('change');

                        sectionCrear.classList.add('hidden');
                        sectionBuscar.classList.remove('hidden');

                        document.getElementById('new_client_nombre').value = '';
                        if (rutInput) rutInput.value = '';
                        document.getElementById('new_client_telefono').value = '';
                        document.getElementById('new_client_email').value = '';

                        checkClienteSeleccionado();
                    } else {
                        const errorDiv = document.getElementById('cliente-api-error');
                        // Mensajes del formulario de Django, legibles (antes: el JSON crudo).
                        const mensajes = Object.values(data.errors || {}).flat();
                        errorDiv.innerText = mensajes.length ? mensajes.join(' ') : 'No se pudo crear el cliente.';
                        errorDiv.classList.remove('hidden');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    document.getElementById('cliente-api-error').innerText = 'Error de conexión';
                    document.getElementById('cliente-api-error').classList.remove('hidden');
                })
                .finally(() => {
                    btnGuardarApi.disabled = false;
                    btnGuardarApi.innerHTML = originalText;
                });
        });
    }

    initMoneyValidation();
}

/* =========================================
   5. ORDENAMIENTO DE TABLAS
   ========================================= */
function initTableSorting() {
    // El botón dentro del encabezado (15-08): se activa también con el teclado. `aria-sort` va en su celda.
    const botones = document.querySelectorAll('button.sortable');
    botones.forEach(boton => {
        boton.addEventListener('click', () => {
            const sortField = boton.getAttribute('data-sort');
            const currentUrl = new URL(window.location.href);
            const currentSort = currentUrl.searchParams.get('orden');
            let newSort = sortField;

            if (currentSort === sortField) {
                newSort = '-' + sortField;
            }
            currentUrl.searchParams.set('orden', newSort);
            window.location.href = currentUrl.toString();
        });
    });
}

/* =========================================
   7. VALIDACIÓN MONETARIA EN VIVO
   ========================================= */
function initMoneyValidation() {
    // Nota: En Cotizaciones, 'id_valor_abonado' no existe, así que esta función
    // retornará de inmediato (return), lo cual es el comportamiento deseado.
    const inputVenta = document.getElementById('id_valor_venta');
    const inputAbono = document.getElementById('id_valor_abonado');
    const btnSubmit = document.getElementById('btn-submit-pedido');
    let describedPorElServidor = inputAbono ? inputAbono.getAttribute('aria-describedby') : null;

    function validarMontos() {
        if (!inputVenta || !inputAbono) return;

        const venta = parseFloat(inputVenta.value) || 0;
        const abono = parseFloat(inputAbono.value) || 0;

        inputAbono.classList.remove('border-red-500', 'focus:ring-red-500');
        let errorMsg = document.getElementById('error-monto-js');
        if (errorMsg) {
            errorMsg.remove();
            // Vuelve a lo que traía del servidor, si traía algo.
            if (describedPorElServidor) inputAbono.setAttribute('aria-describedby', describedPorElServidor);
            else ['aria-describedby', 'aria-invalid'].forEach(a => inputAbono.removeAttribute(a));
        }

        if (abono > venta) {
            // Este mensaje reemplaza al que trajo el servidor: nunca dos a la vez por el mismo abono (15-09).
            if (describedPorElServidor) {
                document.getElementById(describedPorElServidor)?.remove();
                describedPorElServidor = null;
            }
            inputAbono.setAttribute('aria-invalid', 'true');
            inputAbono.classList.add('border-red-500', 'focus:ring-red-500');
            const p = document.createElement('p');
            p.id = 'error-monto-js';
            p.className = 'mb-0 flex items-start gap-1 text-leyenda font-medium text-critico';
            p.setAttribute('role', 'alert');
            p.innerHTML = iconoHtml('cancel-outline', 'text-base') + ' El abono no puede ser mayor al valor total.';
            // Después de la caja del «$», no dentro: así el signo sigue centrado en el campo.
            inputAbono.parentNode.after(p);
            inputAbono.setAttribute('aria-describedby', p.id);

            if (btnSubmit) {
                btnSubmit.disabled = true;
                btnSubmit.classList.add('opacity-50', 'cursor-not-allowed', 'grayscale');
            }
        } else {
            if (btnSubmit) {
                btnSubmit.disabled = false;
                btnSubmit.classList.remove('opacity-50', 'cursor-not-allowed', 'grayscale');
            }
        }
    }

    if (inputVenta && inputAbono) {
        inputVenta.addEventListener('input', validarMontos);
        inputAbono.addEventListener('input', validarMontos);
        inputAbono.addEventListener('keyup', validarMontos);
        inputAbono.addEventListener('change', validarMontos);
    }
}

/* =========================================
   8. LOGICA DE MODALES DE CONFIRMACIÓN
   ========================================= */
function initDetailModals() {
    const modal = document.getElementById('modal-confirmacion');
    if (!modal) return;

    const btnConfirmar = document.getElementById('modal-btn-confirmar');
    const btnCancelar = document.getElementById('modal-btn-cancelar');

    // El disparador está dentro de un formulario POST (04-01, AUD-02-006): «Confirmar» envía ese
    // formulario en vez de navegar con GET. Sin JavaScript, el formulario se envía directo.
    let formularioPendiente = null;

    const triggers = document.querySelectorAll('[data-confirm="true"]');
    triggers.forEach(btn => {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            formularioPendiente = this.closest('form');
            modal.classList.remove('hidden');
        });
    });

    function closeModal() {
        modal.classList.add('hidden');
        formularioPendiente = null;
    }

    if (btnConfirmar) {
        btnConfirmar.addEventListener('click', function () {
            const formulario = formularioPendiente;
            closeModal();
            if (!formulario) return;
            // requestSubmit dispara el evento `submit`, así que `data-bloquear-envio` bloquea el botón.
            if (typeof formulario.requestSubmit === 'function') {
                formulario.requestSubmit();
            } else {
                formulario.submit();
            }
        });
    }

    if (btnCancelar) {
        btnCancelar.addEventListener('click', closeModal);
    }
}

/* =========================================
   9. UTILIDAD: ALERTA GLOBAL
   ========================================= */
function showGlobalAlert(titulo, mensaje) {
    const modal = document.getElementById('modal-alerta-global');
    if (!modal) return;

    document.getElementById('modal-alerta-titulo').innerText = titulo;
    document.getElementById('modal-alerta-mensaje').innerHTML = mensaje;
    const anterior = document.activeElement;
    modal.classList.remove('hidden');

    // El foco pasa al botón y vuelve a donde estaba: el aviso se usa solo con el teclado (15-09).
    const btnCerrar = document.getElementById('btn-cerrar-alerta');
    btnCerrar.onclick = function () {
        modal.classList.add('hidden');
        if (anterior) anterior.focus();
    };
    btnCerrar.focus();
}

/* =========================================
   10. LÓGICA DE ÍTEMS DEL PEDIDO (FINAL UX MEJORADA - TABLA EDITABLE + VALIDACIÓN DECIMALES)
   ========================================= */
function initProductManager() {
    const $selectProd = $('#select-producto');
    const $bloqueDetalle = $('#bloque-detalle-item');
    const inputCant = document.getElementById('input-cantidad');
    const inputPrecio = document.getElementById('input-precio');
    const btnAgregar = document.getElementById('btn-agregar-item');
    const tableBody = document.querySelector('#tabla-items tbody');
    const rowEmpty = document.getElementById('row-empty');
    const cellTotal = document.getElementById('cell-total-pedido');
    const inputJson = document.getElementById('input-items-json');
    const inputVentaTotal = document.getElementById('id_valor_venta');

    let items = [];
    let unidadActual = '';       // Texto legible (Ej: "Metro Cuadrado")
    let codigoUnidadActual = ''; // Código interno (Ej: "METRO_CUADRADO" o "UNITARIO")

    // --- CANDADO DE PRECIO Y AVISO DE DESCUENTO (08-10, RDA-035) ---
    // Ayudan a no equivocarse; NO son seguridad: el servidor guarda el precio que llega (Épica 09).
    const formulario = document.getElementById('pedidoForm');
    const casilla = document.getElementById('casilla-editar-precio'); // solo la tiene un superusuario
    const mensajesPrecio = document.getElementById('mensajes-precio');
    const regionAviso = document.getElementById('region-aviso-precio');
    // Porcentaje bajo el catálogo desde el que se avisa; 0 = esta pantalla no avisa (cotizaciones).
    const umbral = parseInt(formulario.dataset.umbralDescuento, 10) || 0;
    let productoElegido = '';    // id del producto del campo de agregar

    function candadoAbierto() {
        return Boolean(casilla && casilla.checked);
    }

    // El precio de lista (bruto) sale de la opción del selector, que trae todos los productos.
    function precioDeCatalogo(productoId) {
        const opcion = Array.from($selectProd[0].options).find(o => o.value === String(productoId));
        return opcion ? parseInt(opcion.getAttribute('data-precio'), 10) || 0 : 0;
    }

    // Con enteros: justo el 15 % no avisa. Sin precio de catálogo no hay con qué comparar.
    function hayDescuentoFuerte(precio, catalogo) {
        return umbral > 0 && catalogo > 0 && precio * 100 < catalogo * (100 - umbral);
    }

    function textoPesos(monto) {
        return '$' + monto.toLocaleString('es-CL');
    }

    function crearAviso(lineas) {
        const aviso = document.createElement('div');
        aviso.className = 'mt-1 flex items-start gap-1 text-xs font-semibold text-urgente';
        aviso.innerHTML = iconoHtml('warning-outline', 'text-sm mt-0.5');
        const texto = document.createElement('span');
        lineas.forEach(linea => {
            const renglon = document.createElement('span');
            renglon.className = 'block';
            renglon.textContent = linea;
            texto.appendChild(renglon);
        });
        aviso.appendChild(texto);
        return aviso;
    }

    // Se escribe solo si cambia: así el mismo aviso no se anuncia dos veces.
    function anunciarDescuento(nombre, precio, productoId) {
        if (!regionAviso) return;
        const texto = hayDescuentoFuerte(precio, precioDeCatalogo(productoId))
            ? `${String(nombre).trim()}: más de ${umbral} % bajo el precio actual del catálogo.`
            : '';
        if (regionAviso.textContent !== texto) regionAviso.textContent = texto;
    }

    function nombreElegido() {
        const seleccion = $selectProd.select2('data');
        return seleccion && seleccion.length > 0 ? seleccion[0].text : 'Producto';
    }

    // Estado del campo de agregar: cerrado o abierto, y el texto que lleva debajo.
    function actualizarCampoDePrecio() {
        if (!inputPrecio || !mensajesPrecio) return;
        const catalogo = productoElegido === '' ? 0 : precioDeCatalogo(productoElegido);
        const sinPrecio = productoElegido !== '' && catalogo <= 0;
        // Un producto sin precio de catálogo se escribe a mano: se abre solo para él, y solo a quien puede.
        inputPrecio.readOnly = !(candadoAbierto() || (sinPrecio && casilla));
        mensajesPrecio.textContent = '';
        if (sinPrecio) {
            const nota = document.createElement('div');
            nota.className = 'mt-1 text-xs text-slate-600 dark:text-slate-300';
            nota.textContent = casilla
                ? 'Sin precio en el catálogo: escríbelo.'
                : 'Sin precio en el catálogo. Solo un administrador puede ponerlo.';
            mensajesPrecio.appendChild(nota);
        } else if (hayDescuentoFuerte(parseInt(inputPrecio.value, 10), catalogo)) {
            mensajesPrecio.appendChild(crearAviso(
                [`Más de ${umbral} % bajo el precio actual del catálogo (${textoPesos(catalogo)})`]));
        }
    }

    function aplicarCandado() {
        // Al cerrar, el campo de agregar vuelve al precio de catálogo; las filas conservan el suyo.
        if (!candadoAbierto() && productoElegido !== '' && precioDeCatalogo(productoElegido) > 0) {
            inputPrecio.value = precioDeCatalogo(productoElegido);
        }
        actualizarCampoDePrecio();
        tableBody.querySelectorAll('input[type="number"]').forEach(campo => {
            campo.readOnly = !candadoAbierto();
        });
    }

    if (casilla) {
        casilla.addEventListener('change', aplicarCandado);
        // Siempre parte cerrada, también cuando «atrás» recupera la página desde la caché.
        window.addEventListener('pageshow', function (e) {
            if (!e.persisted) return;
            casilla.checked = false;
            aplicarCandado();
        });
    }

    if (inputPrecio) {
        inputPrecio.addEventListener('input', actualizarCampoDePrecio);
        inputPrecio.addEventListener('change', () => {
            if (productoElegido !== '') {
                anunciarDescuento(nombreElegido(), parseInt(inputPrecio.value, 10), productoElegido);
            }
        });
        // Al entrar a un precio abierto se selecciona entero: lo que se escribe lo reemplaza.
        inputPrecio.addEventListener('focus', () => {
            if (!inputPrecio.readOnly) inputPrecio.select();
        });
    }

    // --- NUEVO: CARGAR DATOS SI ESTAMOS EDITANDO ---
    if (inputJson && inputJson.value) {
        try {
            items = JSON.parse(inputJson.value);
            setTimeout(() => {
                renderTable();
            }, 100);
        } catch (e) {
            console.error("Error al cargar ítems existentes:", e);
        }
    }

    // --- HELPER: OCULTAR Y LIMPIAR BLOQUE DETALLE ---
    function ocultarBloqueDetalle() {
        $selectProd.val(null).trigger('change');
        $bloqueDetalle.addClass('opacity-0');
        setTimeout(() => {
            $bloqueDetalle.addClass('hidden');
            inputCant.value = 1;
            inputPrecio.value = '';
            unidadActual = '';
            codigoUnidadActual = ''; // Limpiamos también el código
            productoElegido = '';
            actualizarCampoDePrecio();
        }, 500);
    }

    // A. AUTO-POBLAR PRECIO Y UNIDAD (Y CAPTURAR CÓDIGO)
    $selectProd.on('select2:select', function (e) {
        if ($bloqueDetalle.hasClass('hidden')) {
            $bloqueDetalle.removeClass('hidden');
            setTimeout(() => $bloqueDetalle.removeClass('opacity-0'), 50);
        }

        const element = e.params.data.element;

        // Capturamos el texto legible para la tabla
        unidadActual = $(element).attr('data-unidad') || $(element).data('unidad') || '-';

        // --- NUEVO: Capturamos el código interno para la validación ---
        codigoUnidadActual = $(element).attr('data-codigo-unidad') || '';

        // Sin precio de catálogo el campo queda vacío, no en 0 (AUD-05-005).
        productoElegido = String(e.params.data.id);
        // Se vacía la región: si no, el mismo aviso del mismo producto no se volvería a anunciar.
        if (regionAviso) regionAviso.textContent = '';
        const catalogo = precioDeCatalogo(productoElegido);
        inputPrecio.value = catalogo > 0 ? catalogo : '';
        if (catalogo > 0) {
            inputPrecio.classList.add('bg-green-50', 'transition-colors');
            setTimeout(() => inputPrecio.classList.remove('bg-green-50'), 500);
        }
        actualizarCampoDePrecio();

        setTimeout(() => {
            if (inputPrecio.value) inputCant.focus();
            else inputPrecio.focus();
        }, 100);
    });

    $selectProd.on('select2:clear', function (e) {
        ocultarBloqueDetalle();
    });

    // B. SOPORTE TECLA ENTER
    if (inputCant && inputPrecio) {
        [inputCant, inputPrecio].forEach(input => {
            input.addEventListener('keydown', function (e) {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    btnAgregar.click();
                }
            });
        });
    }

    // C. AGREGAR ÍTEM (CON VALIDACIÓN DE DECIMALES)
    if (btnAgregar) {
        btnAgregar.addEventListener('click', function () {
            const prodId = $selectProd.val();
            if (!prodId) {
                showGlobalAlert('Falta información', 'Por favor selecciona un producto de la lista.');
                return;
            }

            const prodNombre = nombreElegido();

            const cantidad = parseFloat(inputCant.value) || 0;
            const precio = parseInt(inputPrecio.value) || 0;

            if (cantidad <= 0) {
                showGlobalAlert('Cantidad Inválida', 'La cantidad debe ser mayor a 0.');
                return;
            }

            // --- VALIDACIÓN DE NEGOCIO: NO DECIMALES EN UNITARIO ---
            // Si la cantidad tiene decimales (el resto de dividir por 1 no es 0)
            if (cantidad % 1 !== 0) {
                // Y el producto es UNITARIO
                if (codigoUnidadActual === 'UNITARIO') {
                    showGlobalAlert(
                        'Cantidad Inválida',
                        `El producto <strong>${prodNombre}</strong> se vende por unidades.<br><br>No puedes ingresar cantidades decimales (como ${cantidad}) para este producto, solo números enteros.`
                    );
                    return;
                }
            }
            // -------------------------------------------------------

            // Un precio vacío no es un precio: un ítem gratis se anota escribiendo 0 (08-10, D7).
            if (inputPrecio.value.trim() === '') {
                showGlobalAlert('Falta el precio', casilla
                    ? 'Escribe el precio. Si va gratis, escribe 0.'
                    : 'Este producto no tiene precio en el catálogo. Solo un administrador puede agregarlo.');
                return;
            }

            items.push({
                producto_id: prodId,
                nombre: prodNombre,
                unidad: unidadActual,
                cantidad: cantidad,
                precio_unitario: precio,
                subtotal: Math.round(cantidad * precio)
            });

            renderTable();
            anunciarDescuento(prodNombre, precio, prodId);
            ocultarBloqueDetalle();
        });
    }

    // D. RENDERIZAR TABLA
    // Con `data-en-bloques` (pedido, 15-09) cada fila es un bloque bajo 768 px, con el nombre de cada dato
    // escrito por CSS: el texto de la celda no cambia. Sin la marca (cotizaciones) las filas son las de antes.
    const enBloques = Boolean(tableBody && tableBody.closest('table').hasAttribute('data-en-bloques'));
    const clasesDeFila = enBloques ? {
        fila: 'hover:bg-elevada transition-colors max-md:grid max-md:grid-cols-[minmax(0,1fr)_auto] max-md:items-center max-md:gap-x-3 max-md:gap-y-2 max-md:p-3',
        producto: 'px-4 py-3 font-medium text-texto [overflow-wrap:anywhere] max-md:col-start-1 max-md:row-start-1 max-md:p-0',
        unidad: "px-4 py-3 text-center text-leyenda text-apoyo max-md:col-span-2 max-md:flex max-md:justify-between max-md:gap-3 max-md:p-0 max-md:before:content-['Unidad']",
        cantidad: "px-4 py-3 text-right font-bold text-texto max-md:col-span-2 max-md:flex max-md:justify-between max-md:gap-3 max-md:p-0 max-md:before:font-normal max-md:before:text-apoyo max-md:before:content-['Cantidad']",
        precio: "px-4 py-3 text-right w-32 max-md:col-span-2 max-md:flex max-md:w-auto max-md:flex-wrap max-md:items-center max-md:justify-between max-md:gap-x-3 max-md:p-0 max-md:before:text-apoyo max-md:before:content-['Precio_unitario']",
        cajaPrecio: 'relative min-w-[8rem] max-md:w-40',
        peso: 'text-apoyo text-leyenda font-bold',
        campoPrecio: 'block w-full !pl-6 !pr-2 text-right tabular-nums max-md:min-h-[44px] max-md:!text-campo md:!text-cuerpo read-only:bg-slate-100 read-only:text-slate-700 read-only:border-dashed dark:read-only:!text-slate-300',
        total: "px-4 py-3 text-right font-bold text-texto whitespace-nowrap max-md:col-span-2 max-md:flex max-md:justify-between max-md:gap-3 max-md:p-0 max-md:before:font-normal max-md:before:text-apoyo max-md:before:content-['Total']",
        quitar: 'px-4 py-3 text-center max-md:col-start-2 max-md:row-start-1 max-md:p-0',
        boton: 'inline-flex h-10 w-10 max-md:h-11 max-md:w-11 items-center justify-center rounded-campo text-apoyo hover:text-critico hover:bg-critico-fondo transition-colors',
        aviso: 'md:whitespace-nowrap max-md:w-full',
    } : {
        fila: 'hover:bg-slate-50 dark:hover:bg-neutral-800/50 transition-colors border-b border-slate-100 dark:border-neutral-800 last:border-0',
        producto: 'px-4 py-3 font-medium text-slate-700 dark:text-slate-200',
        unidad: 'px-4 py-3 text-center text-xs text-slate-500 font-mono bg-slate-50 dark:bg-neutral-800 rounded mx-2',
        cantidad: 'px-4 py-3 text-center text-slate-600 dark:text-slate-400 font-bold',
        precio: 'px-4 py-3 text-right w-32',
        cajaPrecio: 'relative rounded-md shadow-sm',
        peso: 'text-slate-400 sm:text-xs font-bold',
        campoPrecio: 'block w-full rounded border-0 py-1.5 pl-6 pr-2 text-right text-gray-900 ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-primary sm:text-sm sm:leading-6 dark:bg-neutral-800 dark:text-white dark:ring-neutral-700 read-only:bg-slate-100 read-only:text-slate-700 read-only:border-dashed dark:read-only:!text-slate-300',
        total: 'px-4 py-3 text-right font-bold text-slate-900 dark:text-white',
        quitar: 'px-4 py-3 text-center',
        boton: 'p-1 text-slate-400 hover:text-red-500 transition-colors rounded-full hover:bg-red-50 dark:hover:bg-red-900/20',
        aviso: 'whitespace-nowrap',
    };

    window.renderTable = function () {
        tableBody.innerHTML = '';
        let totalAcumulado = 0;

        if (items.length === 0) {
            if (rowEmpty) tableBody.appendChild(rowEmpty);
        } else {
            items.forEach((item, index) => {
                totalAcumulado += item.subtotal;

                const tr = document.createElement('tr');
                tr.dataset.indice = index;
                tr.className = clasesDeFila.fila;
                if (enBloques) tr.setAttribute('role', 'row');

                // El nombre y la unidad se escriben después, como texto: vienen del catálogo, no son HTML.
                const rol = enBloques ? ' role="cell"' : '';
                tr.innerHTML = `
                    <td${rol} class="${clasesDeFila.producto}"></td>
                    <td${rol} class="${clasesDeFila.unidad}"></td>
                    <td${rol} class="${clasesDeFila.cantidad}">${item.cantidad}</td>

                    <td${rol} class="${clasesDeFila.precio}">
                        <div class="${clasesDeFila.cajaPrecio}">
                            <div class="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-2">
                                <span class="${clasesDeFila.peso}">$</span>
                            </div>
                            <input type="number" class="${clasesDeFila.campoPrecio}" value="${item.precio_unitario}">
                        </div>
                    </td>

                    <td${rol} class="${clasesDeFila.total}">$${item.subtotal.toLocaleString('es-CL')}</td>
                    <td${rol} class="${clasesDeFila.quitar}">
                        <button type="button" class="${clasesDeFila.boton}" aria-label="Quitar ítem">
                            ${iconoHtml('delete-outline', 'text-lg')}
                        </button>
                    </td>
                `;
                tr.cells[0].textContent = item.nombre;
                tr.cells[1].textContent = item.unidad;

                // El precio de la fila sigue el mismo candado que el campo de agregar (08-10).
                const precioFila = tr.querySelector('input[type="number"]');
                precioFila.readOnly = !candadoAbierto();
                precioFila.setAttribute('aria-label', `Precio unitario de ${String(item.nombre).trim()}`);
                const catalogo = precioDeCatalogo(item.producto_id);
                if (hayDescuentoFuerte(item.precio_unitario, catalogo)) {
                    const aviso = crearAviso(
                        [`Más de ${umbral} % bajo catálogo`, `Catálogo: ${textoPesos(catalogo)}`]);
                    aviso.id = `aviso-precio-fila-${index}`;
                    // Dos líneas y no cinco (D10): la columna se ensancha y la tabla ya desplaza en horizontal.
                    aviso.classList.add('justify-end', ...clasesDeFila.aviso.split(' '));
                    precioFila.setAttribute('aria-describedby', aviso.id);
                    tr.cells[3].appendChild(aviso);
                }
                tableBody.appendChild(tr);
            });
        }

        if (cellTotal) cellTotal.innerText = '$' + totalAcumulado.toLocaleString('es-CL');
        if (inputJson) inputJson.value = JSON.stringify(items);

        if (inputVentaTotal) {
            inputVentaTotal.value = totalAcumulado;
            inputVentaTotal.dispatchEvent(new Event('input'));
        }
    };

    // E. CAMBIAR EL PRECIO O QUITAR UN ÍTEM
    // Los eventos se escuchan una vez en la tabla (08-07, D10): las filas se rehacen en cada cambio.
    function indiceDeLaFila(elemento) {
        return Number(elemento.closest('tr').dataset.indice);
    }

    if (tableBody) {
        tableBody.addEventListener('change', function (e) {
            if (!e.target.matches('input[type="number"]')) return;
            const item = items[indiceDeLaFila(e.target)];
            // Una fila vaciada no vale 0: vuelve a su precio. El 0 de un ítem gratis se escribe (08-10).
            if (e.target.value.trim() === '') {
                renderTable();
                return;
            }
            item.precio_unitario = parseInt(e.target.value, 10) || 0;
            item.subtotal = Math.round(item.cantidad * item.precio_unitario);
            renderTable();
            anunciarDescuento(item.nombre, item.precio_unitario, item.producto_id);
        });

        // Al entrar a un precio abierto se selecciona entero (AUD-05-005).
        tableBody.addEventListener('focusin', function (e) {
            if (e.target.matches('input[type="number"]') && !e.target.readOnly) e.target.select();
        });

        // Enter confirma el precio (al perder el foco se dispara `change`) y no envía el formulario.
        tableBody.addEventListener('keydown', function (e) {
            if (e.key !== 'Enter' || !e.target.matches('input[type="number"]')) return;
            e.preventDefault();
            e.target.blur();
        });

        tableBody.addEventListener('click', function (e) {
            const boton = e.target.closest('button');
            if (!boton) return;
            items.splice(indiceDeLaFila(boton), 1);
            renderTable();
        });
    }

    // F. CREAR PRODUCTO RÁPIDO (Lógica API)
    const btnToggle = document.getElementById('btn-toggle-crear-producto');
    const divFormProd = document.getElementById('form-crear-producto-rapido');
    const btnCancelProd = document.getElementById('btn-cancelar-prod');
    const btnSaveProd = document.getElementById('btn-guardar-prod-api');

    if (btnToggle) {
        btnToggle.addEventListener('click', () => {
            divFormProd.classList.remove('hidden');
            setTimeout(() => document.getElementById('new_prod_nombre').focus(), 100);
        });
    }

    if (btnCancelProd) {
        btnCancelProd.addEventListener('click', () => {
            divFormProd.classList.add('hidden');
        });
    }

    if (btnSaveProd) {
        btnSaveProd.addEventListener('click', function () {
            const nombre = document.getElementById('new_prod_nombre').value;
            const precio = document.getElementById('new_prod_precio').value;
            const unidad = document.getElementById('new_prod_unidad').value;

            const url = this.getAttribute('data-url');
            const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

            if (!nombre) {
                alert("El nombre del producto es obligatorio");
                return;
            }

            const originalText = this.innerHTML;
            this.innerHTML = iconoHtml('refresh-outline', 'animate-spin text-sm mr-2') + ' Guardando...';
            this.disabled = true;

            fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': csrfToken
                },
                body: new URLSearchParams({
                    'nombre': nombre,
                    'valor_neto': precio || 0,
                    'unidad': unidad,
                    'descripcion': 'Creado desde Pedido Rápido'
                })
            })
                .then(r => r.json())
                .then(data => {
                    if (data.success) {
                        const newOption = new Option(data.nombre, data.id, true, true);

                        $(newOption).attr('data-precio', data.precio);
                        $(newOption).data('precio', data.precio);

                        $(newOption).attr('data-unidad', data.unidad); // Texto
                        $(newOption).data('unidad', data.unidad);

                        // Aseguramos que el producto rápido también tenga su código (asumimos que viene del backend o lo inferimos)
                        // Nota: Para productos rápidos creados al vuelo, idealmente el backend debe devolver el código también.
                        // Por ahora, como el select de "crear rápido" tiene values en mayúsculas (UNITARIO), podemos usar eso.
                        $(newOption).attr('data-codigo-unidad', unidad);

                        $selectProd.append(newOption).trigger('change');

                        $selectProd.trigger({
                            type: 'select2:select',
                            params: {
                                data: {
                                    element: newOption,
                                    id: data.id,
                                    text: data.nombre
                                }
                            }
                        });

                        divFormProd.classList.add('hidden');
                        document.getElementById('new_prod_nombre').value = '';
                        document.getElementById('new_prod_precio').value = '';
                        document.getElementById('new_prod_unidad').value = 'UNITARIO';
                    } else {
                        alert("Error: " + JSON.stringify(data.errors));
                    }
                })
                .catch(err => {
                    console.error(err);
                    alert("Error de conexión");
                })
                .finally(() => {
                    this.innerHTML = originalText;
                    this.disabled = false;
                });
        });
    }
}

/* =========================================
   11. ACORDEONES DEL MENÚ LATERAL
   ========================================= */
// El acceso no tiene menú: sin botones, no hay nada que hacer.
function initSidebarAccordions() {
    function poner(boton, abierto) {
        document.querySelector(boton.dataset.target).classList.toggle('hidden', !abierto);
        boton.setAttribute('aria-expanded', String(abierto));
        boton.querySelector('.chevron-icon')?.classList.toggle('rotate-180', abierto);
    }

    document.querySelectorAll('.btn-accordion').forEach(boton => {
        boton.addEventListener('click', () => poner(boton, boton.getAttribute('aria-expanded') !== 'true'));
    });

    // Se abre la sección de la pantalla actual: su enlace es el que lleva aria-current (15-02).
    const activo = document.querySelector('.accordion-content a[aria-current="page"]');
    // En detalles, ediciones y confirmaciones no hay enlace activo: la plantilla marca la sección (15-02).
    const seccion = activo
        ? activo.closest('.accordion-content')
        : document.querySelector('.accordion-content[data-seccion-actual]');
    if (!seccion) return;
    const boton = document.querySelector(`[data-target="#${seccion.id}"]`);
    if (boton) poner(boton, true);
}

/* =========================================
   11 B. MENÚ LATERAL BAJO 1024 px (15-02)
   =========================================
   El menú es el mismo <aside> de escritorio: aquí se abre encima del contenido. Mientras está abierto, la
   barra y el contenido quedan `inert` (no reciben foco ni toques) y el foco da la vuelta dentro del menú.
   Se cierra con su botón, con Escape, tocando el fondo, al elegir un enlace o al ensanchar la ventana. */
function initMenuLateral() {
    const menu = document.getElementById('menu-lateral');
    const abrir = document.getElementById('btn-abrir-menu');
    const cerrar = document.getElementById('btn-cerrar-menu');
    const fondo = document.getElementById('fondo-menu');
    if (!menu || !abrir || !cerrar || !fondo) return;

    const escritorio = window.matchMedia('(min-width: 1024px)');
    let abierto = false;

    function mostrar(estado) {
        abierto = estado;
        menu.classList.toggle('hidden', !estado);
        menu.classList.toggle('flex', estado);
        fondo.classList.toggle('hidden', !estado);
        abrir.setAttribute('aria-expanded', String(estado));
        document.querySelectorAll('[data-fuera-del-menu]').forEach(parte => {
            parte.inert = estado;
        });
    }

    function cerrarYVolver() {
        if (!abierto) return;
        mostrar(false);
        abrir.focus();
    }

    function darLaVuelta(evento) {
        // Solo lo que se ve: los enlaces de una sección cerrada no reciben el foco.
        const controles = Array.from(menu.querySelectorAll('a[href], button:not([disabled])'))
            .filter(control => control.getClientRects().length > 0);
        const primero = controles[0];
        const ultimo = controles[controles.length - 1];
        const fueraDelMenu = !menu.contains(document.activeElement);
        if (evento.shiftKey && (fueraDelMenu || document.activeElement === primero)) {
            evento.preventDefault();
            ultimo.focus();
        } else if (!evento.shiftKey && (fueraDelMenu || document.activeElement === ultimo)) {
            evento.preventDefault();
            primero.focus();
        }
    }

    abrir.addEventListener('click', () => {
        mostrar(true);
        cerrar.focus();
    });
    cerrar.addEventListener('click', cerrarYVolver);
    fondo.addEventListener('click', cerrarYVolver);
    menu.addEventListener('click', evento => {
        if (evento.target.closest('a[href]')) cerrarYVolver();
    });
    document.addEventListener('keydown', evento => {
        if (!abierto) return;
        if (evento.key === 'Escape') cerrarYVolver();
        else if (evento.key === 'Tab') darLaVuelta(evento);
    });
    escritorio.addEventListener('change', evento => {
        if (evento.matches && abierto) mostrar(false);
    });
}

/* =========================================
   12. LÓGICA DE ABONO Y METODO DE PAGO
   (Funciona en Crear Pedido y Convertir Cotización)
   ========================================= */
function initConversionLogic() {
    // Intentamos buscar por el ID de Django (id_valor_abonado) o el manual (valor_abonado)
    const inputAbono = document.getElementById('id_valor_abonado') || document.getElementById('valor_abonado');
    const selectMetodo = document.getElementById('metodo_pago');
    const containerMetodo = document.getElementById('container-metodo');

    if (!inputAbono || !selectMetodo) return;

    function toggleMetodo() {
        const monto = parseFloat(inputAbono.value) || 0;

        if (monto > 0) {
            // HABILITAR
            selectMetodo.disabled = false;
            selectMetodo.classList.remove('cursor-not-allowed', 'bg-slate-100');
            selectMetodo.classList.add('bg-white', 'dark:bg-neutral-800'); // Añadido soporte dark mode

            if (containerMetodo) containerMetodo.classList.remove('opacity-50');
        } else {
            // DESHABILITAR
            selectMetodo.disabled = true;
            selectMetodo.classList.add('cursor-not-allowed', 'bg-slate-100');
            selectMetodo.classList.remove('bg-white', 'dark:bg-neutral-800');

            if (containerMetodo) containerMetodo.classList.add('opacity-50');
        }
    }

    // Escuchar eventos
    inputAbono.addEventListener('input', toggleMetodo);
    inputAbono.addEventListener('change', toggleMetodo);

    // Ejecutar al inicio
    toggleMetodo();
}

/* =========================================
   12. BLOQUEO DEL BOTÓN AL ENVIAR (03-04, AUD-04-001, DESIGN.md 5.1)
   =========================================
   Un formulario con el atributo `data-bloquear-envio` deshabilita sus botones de envío en el primer
   envío y muestra «Guardando…» (o el texto que lleve el atributo). El segundo envío se descarta.
   Al volver con «atrás» el navegador puede recuperar la página desde su caché: `pageshow` los reactiva.
   `pedido_form.html` conserva su propio script de la 00-07 y no usa este atributo (decisión 8-C). */
function bloquearBoton(boton, texto) {
    if (boton.dataset.original === undefined) {
        boton.dataset.original = boton.innerHTML;
    }
    boton.disabled = true;
    boton.setAttribute('aria-busy', 'true');
    boton.style.cursor = 'wait';
    boton.style.opacity = '0.75';
    boton.innerHTML = iconoHtml('autorenew-outline', 'mr-2 text-xl animate-spin');
    const etiqueta = document.createElement('span');
    etiqueta.textContent = texto || 'Guardando…';
    boton.appendChild(etiqueta);
}

function desbloquearBoton(boton) {
    if (boton.dataset.original !== undefined) {
        boton.innerHTML = boton.dataset.original;
        delete boton.dataset.original;
    }
    boton.disabled = false;
    boton.setAttribute('aria-busy', 'false');
    boton.style.cursor = '';
    boton.style.opacity = '';
}

function initBloqueoEnvio() {
    document.querySelectorAll('form[data-bloquear-envio]').forEach(function (form) {
        const texto = form.getAttribute('data-bloquear-envio') || 'Guardando…';
        const botones = function () {
            return form.querySelectorAll('button[type="submit"]');
        };
        let enviando = false;

        form.addEventListener('submit', function (evento) {
            if (enviando) {
                evento.preventDefault();
                return;
            }
            enviando = true;
            botones().forEach(function (boton) {
                bloquearBoton(boton, texto);
            });
            // Si otro controlador cancela el envío, los botones vuelven a estar disponibles.
            setTimeout(function () {
                if (evento.defaultPrevented) {
                    enviando = false;
                    botones().forEach(desbloquearBoton);
                }
            }, 0);
            // Una respuesta de descarga no navega y `pageshow` no llega: con `data-desbloquear-ms`
            // los botones vuelven a estar disponibles tras ese tiempo (04-01, respaldo).
            const espera = parseInt(form.getAttribute('data-desbloquear-ms'), 10);
            if (espera > 0) {
                setTimeout(function () {
                    enviando = false;
                    botones().forEach(desbloquearBoton);
                }, espera);
            }
        });

        window.addEventListener('pageshow', function () {
            enviando = false;
            botones().forEach(desbloquearBoton);
        });
    });
}
