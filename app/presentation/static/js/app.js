// JavaScript Principal - Sistema Cáritas

// Utilidades
const Utils = {
    // Formatear fecha
    formatDate: function(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('es-PE', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit'
        });
    },

    // Formatear moneda
    formatMoney: function(amount, currency = 'PEN') {
        return new Intl.NumberFormat('es-PE', {
            style: 'currency',
            currency: currency
        }).format(amount);
    },

    // Mostrar loading
    showLoading: function(elementId) {
        $(`#${elementId}`).html('<div class="text-center"><div class="spinner-border" role="status"><span class="visually-hidden">Cargando...</span></div></div>');
    },

    // Mostrar mensaje
    showMessage: function(message, type = 'info') {
        const alertHtml = `
            <div class="alert alert-${type} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        $('.container').first().prepend(alertHtml);
        
        // Auto-ocultar después de 5 segundos
        setTimeout(function() {
            $('.alert').alert('close');
        }, 5000);
    },

    // Confirmar acción
    confirmAction: function(message) {
        return confirm(message);
    }
};

// Validaciones
const Validator = {
    // Validar email
    isValidEmail: function(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    },

    // Validar DNI
    isValidDNI: function(dni) {
        return /^\d{8}$/.test(dni);
    },

    // Validar RUC
    isValidRUC: function(ruc) {
        return /^\d{11}$/.test(ruc);
    },

    // Validar monto
    isValidAmount: function(amount) {
        return !isNaN(amount) && parseFloat(amount) > 0;
    }
};

// Inicialización al cargar la página
$(document).ready(function() {
    console.log('Sistema Cáritas - Aplicación iniciada');

    // Inicializar tooltips de Bootstrap
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Inicializar popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-cerrar alerts después de 5 segundos
    setTimeout(function() {
        $('.alert').fadeOut('slow');
    }, 5000);
});

// Exportar utilidades globalmente
window.Utils = Utils;
window.Validator = Validator;
