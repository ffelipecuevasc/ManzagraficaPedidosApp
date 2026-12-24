// Muestra el valor con IVA mientras se escribe el neto. Solo es una ayuda: el bruto lo calcula el
// servidor al guardar. Está en su archivo, y no en la plantilla, por la política de contenido (08-08, D1).
document.addEventListener('DOMContentLoaded', function() {
    const inputNeto = document.getElementById('input-neto');
    const inputBruto = document.getElementById('input-bruto-visual');

    function calcularBruto() {
        const neto = parseInt(inputNeto.value) || 0;
        // Cálculo simple de IVA: Neto * 1.19
        const bruto = Math.round(neto * 1.19);

        // Formatear a pesos chilenos
        inputBruto.value = bruto.toLocaleString('es-CL');
    }

    if(inputNeto && inputBruto) {
        inputNeto.addEventListener('input', calcularBruto);
        inputNeto.addEventListener('change', calcularBruto);
        // Calcular al inicio por si es edición y ya trae valor
        calcularBruto();
    }
});
