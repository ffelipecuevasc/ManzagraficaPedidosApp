// Tema y barrido de Tailwind CSS v3 (RDA-010, 08-05). Se compila con `python scripts/compilar_css.py`.
//
// Tailwind solo escribe las clases que encuentra COMPLETAS en los archivos de la lista de abajo. Un archivo
// nuevo con clases fuera de esas rutas se agrega a la lista; si no, sus clases no existen en el CSS.
module.exports = {
  darkMode: 'class',
  content: [
    './templates/**/*.html',
    './pedidos/templates/**/*.html',
    './static/js/**/*.js',
    './pedidos/base_datos.py',
    './pedidos/forms.py',
  ],
  theme: {
    extend: {
      colors: {
        primary: '#FBBF24', // Amarillo Manzagrafica
        'background-light': '#F9FAFB',
        'background-dark': '#0A0A0A',
        'card-dark': '#171717',
        'border-dark': '#262626',
      },
      // Solo el color del TEXTO `primary` cambia con el tema (AUD-02-017): los fondos y bordes `primary` siguen
      // con el amarillo de arriba. La variable se define en frontend/entrada.css.
      textColor: {
        primary: 'rgb(var(--texto-primary) / <alpha-value>)',
      },
      fontFamily: {
        display: ['Bebas Neue', 'sans-serif'],
        sans: ['Inter', 'sans-serif'],
      },
    },
  },
  plugins: [require('@tailwindcss/forms'), require('@tailwindcss/typography')],
};
