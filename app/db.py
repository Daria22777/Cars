class Product:
    def __init__(self, id, name, count, price):
        self.id = id
        self.name = name
        self.count = count
        self.price = price

products = [
    Product(1, "BMW M5 (G60)", 1, 18000000),
    Product(2, "BMW M5 Competition",34, 10000000)
]