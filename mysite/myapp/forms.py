from django import forms
from .models import Item

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['item_name','item_desc','item_price','item_image','dietary_type']
        widgets = {
            "item_name":forms.TextInput(attrs={"placeholder":"EX: Spaghetti Bolognese","class":"form-input w-full px-4 py-3 rounded-xl border-2 border-orange-200 focus:border-orange-500 focus:outline-none bg-white"}),
            "item_desc":forms.Textarea(attrs={"placeholder":"EX: Classic Italian pasta with rich meat sauce","required":True,"class":"form-input w-full px-4 py-3 rounded-xl border-2 border-orange-200 focus:border-orange-500 focus:outline-none bg-white","rows":4}),
            "item_price":forms.NumberInput(attrs={"placeholder":"EX: 150","required":True,"class":"form-input w-full px-4 py-3 rounded-xl border-2 border-orange-200 focus:border-orange-500 focus:outline-none bg-white"}),
            "item_image":forms.URLInput(attrs={"placeholder":"EX: https://example.com/image.jpg","required":False,"class":"form-input w-full px-4 py-3 rounded-xl border-2 border-orange-200 focus:border-orange-500 focus:outline-none bg-white"}),
            "dietary_type":forms.Select(attrs={"class":"form-input w-full px-4 py-3 rounded-xl border-2 border-orange-200 focus:border-orange-500 focus:outline-none bg-white"}),
        }

    def clean_item_price(self):
        price = self.cleaned_data.get('item_price')
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price