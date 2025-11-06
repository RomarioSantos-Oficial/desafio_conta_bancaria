from abc import ABC, abstractmethod
from datetime import datetime


class Cliente:
    """Representa um cliente do banco."""
    def __init__(self, endereco: str):
        self.endereco = endereco
        self.contas: list = []
    def realizar_transacao(self, conta, transacao):
        """Executa o método de registro da transação na conta."""
        return transacao.registrar(conta)
    def adicionar_conta(self, conta):
        self.contas.append(conta)

class PessoaFisica(Cliente):
    def __init__(self, nome: str, data_nascimento: datetime, cpf: str, endereco: str):
        super().__init__(endereco)
        self.nome = nome
        self.cpf = cpf
        self.data_nascimento = data_nascimento
        

class Historico:
    def __init__(self):
        # CORRIGIDO: Atributo interno com nome diferente da propriedade
        self._transacoes: list = []
    
    @property
    def transacoes(self):
        # CORRIGIDO: Retorna o atributo interno
        return self._transacoes
    
    def adicionar_transacao(self, transacao):
        # Acessa o atributo interno _transacoes diretamente
        self._transacoes.append({
            "tipo": transacao.__class__.__name__,
            "valor": transacao.valor,
            "data": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        })

    def imprimir(self):
        print("\n================ EXTRATO ================")
        # Acessa o atributo interno para impressão
        if not self._transacoes:
            print("Não foram realizadas movimentações.")
        else:
            for transacao in self._transacoes:
                print(f"{transacao['tipo']}:\t\t R$ {transacao['valor']:.2f} ({transacao['data']})")
        print("=========================================")


class Conta:
    AGENCIA = "0001" 
    
    def __init__(self, numero: int, cliente: Cliente):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = Conta.AGENCIA
        self._cliente = cliente
        self._historico = Historico()
    
    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico
    

    def sacar(self, valor: float) -> bool:
        saldo = self.saldo
        
        if valor <= 0:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False
        elif valor > saldo:
            print("\n@@@ Operação falhou! Você não tem saldo suficiente. @@@")
            return False
        else:
            self._saldo -= valor
            return True
        
    def depositar(self, valor: float) -> bool:
        if valor > 0:
            self._saldo += valor
            return True
        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

class ContaCorrente(Conta):
    
    def __init__(self, numero: int, cliente: Cliente, limite: float = 500.0, limite_saques: int = 3):
        super().__init__(numero, cliente)
        self._limite = limite
        self._limite_saques = limite_saques
        
    def sacar(self, valor):
        
        # Acessa a lista de transações através da propriedade 'historico' (que retorna o objeto Historico)
        # e da propriedade 'transacoes' (que retorna a lista _transacoes)
        numero_saques = len([
            transacao for transacao in self.historico.transacoes
            if transacao['tipo'] == "Saque"
        ])
        
        excedeu_limite_valor = valor > self._limite
        excedeu_limite_saques = numero_saques >= self._limite_saques
        
        if excedeu_limite_saques:
            print(f"\n@@@ Operação falhou! Número máximo de {self._limite_saques} saques diários atingido. @@@")
            return False 

        elif excedeu_limite_valor:
            print(f"\n@@@ Operação falhou! O valor do saque excede o limite de R$ {self._limite:.2f}. @@@")
            return False
    
        # Chama a lógica de saque da classe base
        if super().sacar(valor):
            print("\n=== Saque realizado com sucesso! ===")
            return True
        
        return False
        
    def __str__(self):
        return f"""\
            Agência:\t{self.agencia}
            C/C:\t\t{self.numero}
            Titular:\t{self.cliente.nome}
            Limitação:\t R$ {self._limite:.2f} por saque / {self._limite_saques} saques/dia
        """

class Transacao(ABC):
    def __init__(self, valor: float):
        self._valor = valor
    @property
    def valor(self):
        return self._valor
    
    @abstractmethod
    def registrar(self, conta):
        pass

class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor
        
    @property
    def valor(self):
        return self._valor
    
    def registrar(self, conta):
        sucesso_transacao = conta.depositar(self.valor)
        
        if sucesso_transacao:
            conta.historico.adicionar_transacao(self)
    
class Saque(Transacao):
    def __init__(self, valor: float):
        super().__init__(valor)
        
    @property
    def valor(self):
        return self._valor
    
    def registrar(self, conta):
        sucesso_transacao = conta.sacar(self.valor)
        if sucesso_transacao:
              conta.historico.adicionar_transacao(self)
              


# ----------------------------------------------------
# Exemplo de Uso (Testando as correções)
# ----------------------------------------------------

print("--- EXECUTANDO EXEMPLO DE USO ---")

# 1. Criar Cliente e Conta
cliente1 = PessoaFisica(
    nome="João da Silva", 
    data_nascimento=datetime(1985, 10, 15), 
    cpf="123.456.789-00", 
    endereco="Rua das Flores, 100 - Bairro Centro"
)

# Conta Corrente: Limite de R$500.00 por saque e 3 saques por dia.
conta1 = ContaCorrente.nova_conta(cliente=cliente1, numero=1)
cliente1.adicionar_conta(conta1)

print(f"\nDetalhes da Conta:\n{conta1}")

# 2. Realizar Transações
transacao_deposito = Deposito(valor=1000.50)
cliente1.realizar_transacao(conta1, transacao_deposito)

# Saque 1 (Permitido)
transacao_saque1 = Saque(valor=200.00)
cliente1.realizar_transacao(conta1, transacao_saque1)

# Saque 2 (Permitido)
transacao_saque2 = Saque(valor=150.00)
cliente1.realizar_transacao(conta1, transacao_saque2)

# Saque 3 (Permitido - Último saque do dia)
transacao_saque3 = Saque(valor=100.00)
cliente1.realizar_transacao(conta1, transacao_saque3)

# Saque 4 (DEVE FALHAR por limite diário atingido)
transacao_saque4 = Saque(valor=10.00)
print("\n--- Tentativa de 4º Saque ---")
cliente1.realizar_transacao(conta1, transacao_saque4)

# Saque de valor maior que o limite (DEVE FALHAR por limite de valor)
transacao_saque_limite = Saque(valor=600.00)
print("\n--- Tentativa de Saque Acima do Limite ---")
cliente1.realizar_transacao(conta1, transacao_saque_limite)


# 3. Consultar Saldo e Histórico
print(f"\nSaldo atual da conta {conta1.numero}: R$ {conta1.saldo:.2f}")
conta1.historico.imprimir()