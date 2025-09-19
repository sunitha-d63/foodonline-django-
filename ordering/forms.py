from django import forms

class CheckoutForm(forms.Form):
    PAYMENT_METHODS = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('paypal', 'PayPal'),
        ('cash_on_delivery', 'Cash on Delivery'),
    ]
    
    customer_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Your full name'}))
    customer_email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'your.email@example.com'}))
    customer_phone = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'placeholder': 'Your phone number'}))
    delivery_address = forms.CharField(widget=forms.Textarea(attrs={'placeholder': 'Your complete delivery address', 'rows': 3}))
    special_instructions = forms.CharField(
        required=False, 
        widget=forms.Textarea(attrs={'placeholder': 'Any special instructions for delivery', 'rows': 2})
    )
    payment_method = forms.ChoiceField(choices=PAYMENT_METHODS, widget=forms.RadioSelect)