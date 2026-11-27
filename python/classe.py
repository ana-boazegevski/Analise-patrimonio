class Gatinho: 
    def __init__(self, nome, cor, raca): 
        self.nome = nome
        self.cor = cor 
        self.raca = raca
    def miar(self):
        return f"{self.nome} diz miau!!!!!!!! Porque ele quer agua"
cat1 = Gatinho("Chiclete", "cinza", "gordo") 
cat2 = Gatinho("Blanca", "rajada", "vesga")
print(cat1.miar())
