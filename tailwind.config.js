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
        // Tokens del sistema de diseño (15-01, DESIGN.md 2.4). El valor de cada modo está en la variable
        // CSS de frontend/entrada.css: `bg-tarjeta text-apoyo` sirve en claro y en oscuro sin `dark:`.
        fondo: 'rgb(var(--fondo) / <alpha-value>)',
        tarjeta: 'rgb(var(--tarjeta) / <alpha-value>)',
        elevada: 'rgb(var(--elevada) / <alpha-value>)',
        linea: 'rgb(var(--linea) / <alpha-value>)',
        control: 'rgb(var(--control) / <alpha-value>)',
        texto: 'rgb(var(--texto) / <alpha-value>)',
        apoyo: 'rgb(var(--apoyo) / <alpha-value>)',
        acento: 'rgb(var(--acento) / <alpha-value>)',
        foco: 'rgb(var(--foco) / <alpha-value>)',
        marca: 'rgb(var(--marca) / <alpha-value>)',
        critico: {
          DEFAULT: 'rgb(var(--critico) / <alpha-value>)',
          fondo: 'rgb(var(--critico-fondo) / <alpha-value>)',
          borde: 'rgb(var(--critico-borde) / <alpha-value>)',
        },
        urgente: {
          DEFAULT: 'rgb(var(--urgente) / <alpha-value>)',
          fondo: 'rgb(var(--urgente-fondo) / <alpha-value>)',
          borde: 'rgb(var(--urgente-borde) / <alpha-value>)',
        },
        normal: {
          DEFAULT: 'rgb(var(--normal) / <alpha-value>)',
          fondo: 'rgb(var(--normal-fondo) / <alpha-value>)',
          borde: 'rgb(var(--normal-borde) / <alpha-value>)',
        },
        agendar: {
          DEFAULT: 'rgb(var(--agendar) / <alpha-value>)',
          fondo: 'rgb(var(--agendar-fondo) / <alpha-value>)',
          borde: 'rgb(var(--agendar-borde) / <alpha-value>)',
        },
        info: {
          DEFAULT: 'rgb(var(--info) / <alpha-value>)',
          fondo: 'rgb(var(--info-fondo) / <alpha-value>)',
          borde: 'rgb(var(--info-borde) / <alpha-value>)',
        },
      },
      // Escala tipográfica (DESIGN.md 3.1). Los nombres no pueden repetir los de un color: `text-` sirve
      // para los dos.
      fontSize: {
        'titulo-pagina': '2.75rem', // 44 px
        'titulo-pagina-movil': '2.25rem', // 36 px
        'titulo-zona': '1.75rem', // 28 px
        'titulo-zona-movil': '1.625rem', // 26 px
        'cifra-principal': '4rem', // 64 px
        'cifra-principal-mayor': '4.5rem', // 72 px
        'cifra-secundaria': '2.25rem', // 36 px
        'cifra-secundaria-mayor': '3rem', // 48 px
        'titulo-tarjeta': '1.125rem', // 18 px
        cuerpo: '0.875rem', // 14 px
        campo: '1rem', // 16 px
        leyenda: '0.75rem', // 12 px
        'leyenda-mayor': '0.8125rem', // 13 px
      },
      // Radios y sombra (DESIGN.md 4). La sombra no puede llamarse como un color: `shadow-` sirve para los dos.
      borderRadius: {
        campo: '0.5rem', // campos y botones
        tarjeta: '0.75rem', // tarjetas y tablas
        completo: '9999px', // estados y avatar
      },
      boxShadow: {
        suave: 'var(--sombra-suave)',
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
