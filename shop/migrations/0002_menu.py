from django.db import migrations

F = "Vanilla,Pineapple,Mango,Strawberry,Chocolate,Red Velvet,Blueberry"
MENU = [
    ("500 g cakes", "", F, [550,580,590,590,650,620,640]),
    ("1 kg cakes", "", F, [1050,1100,1120,1120,1250,1180,1220]),
    ("2 kg cakes", "", F, [1750,1850,1900,1900,2090,1950,2020]),
    ("Bento cakes", "", F, [260,270,280,280,300,310,310]),
    ("Jar cakes", "", F, [120,130,130,130,140,140,140]),
    ("Muffins", "Pack of 4", "Vanilla,Mango / Pineapple,Strawberry / Chocolate,Blueberry / Red Velvet", [100,110,115,120]),
    ("Cupcakes", "Pack of 4", "Vanilla,Chocolate,Red Velvet", [150,170,160]),
    ("Cookies", "Pack of 8", "Vanilla Choco Chip,Chocolate Choco Chip,Coconut,Red Velvet", [150,160,150,160]),
    ("Brownies", "", "Classic chocolate brownie,White chocolate drizzle,Milk chocolate drizzle,Dark chocolate drizzle,Tri choco drizzle", [85,100,100,100,110]),
    ("Parfaits", "Protein about 12–14 g", "Banana & Almond,Dry Fruits & Seeds", [100,120]),
]

def load(apps, schema_editor):
    Category = apps.get_model("shop", "Category")
    Item = apps.get_model("shop", "Item")
    for i, (name, note, names, prices) in enumerate(MENU):
        c = Category.objects.create(name=name, note=note, order=i)
        for j, (n, p) in enumerate(zip(names.split(","), prices)):
            Item.objects.create(category=c, name=n, price=p, order=j)

class Migration(migrations.Migration):
    dependencies = [("shop", "0001_initial")]
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]
