document.addEventListener('DOMContentLoaded', function() {

    const radios = document.querySelectorAll('#paymentContainer input[type="radio"]');
    const cardFields = document.getElementById('cardFields');

    radios.forEach(radio => {
        radio.addEventListener('change', () => {
            if (radio.value === 'credit_card' || radio.value === 'debit_card') {
                cardFields.style.display = 'block';
            } else {
                cardFields.style.display = 'none';
            }
        });
    });

    const checked = document.querySelector('#paymentContainer input[type="radio"]:checked');
    if (checked && (checked.value === 'credit_card' || checked.value === 'debit_card')) {
        cardFields.style.display = 'block';
    }

    const inputs = document.querySelectorAll('input, textarea, select');
    inputs.forEach(input => input.classList.add('form-control'));
});
