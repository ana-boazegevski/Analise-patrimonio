""" class Vehicle:
  def __init__(self, modelo, max_s, miles):
    self.modelo = modelo
    self.max_s = max_s
    self.miles = miles
carro1 = Vehicle("Tesla Model S", 250, 18)
print(f"modelo: {carro1.modelo}, max_s: {carro1.max_s}, miles: {carro1.miles}") """

class rectangle:
    def __init__(self, largura, altura):
        self.largura = largura
        self.altura = altura
    def perimetro(self):
        return 2 * (self.altura) + 2 * (self.largura)
    def area(self):
        return (self.altura) * (self.largura)
retangulo = rectangle(10, 4)
print(f"area: {retangulo.area()}")
print(f"area: {retangulo.perimetro()}")