from abc import ABC, abstractmethod
from datetime import datetime
import textwrap # Importação para formatar o menu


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
        # Armazena o CPF como string limpa, sem pontuações
        self.cpf = cpf.replace('.', '').replace('-', '') 
        self.data_nascimento = data_nascimento
        
class Historico:
    def __init__(self):
        # Atributo interno para armazenar as transações
        self._transacoes: list = []
    
    @property
    def transacoes(self):
        # Retorna o atributo interno
        return self._transacoes
    
    def adicionar_transacao(self, transacao):
        # Acessa o atributo interno _transacoes para adicionar
        self._transacoes.append({
            "tipo": transacao.__class__.__name__,
            "valor": transacao.valor,
            "data": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        })

    def imprimir(self):
        print("\n================ EXTRATO ================")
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
    
    def __init__(self, numero: int, cliente: Cliente, 
                 limite: float = 500.0, 
                 limite_saques_diarios: int = 3,
                 limite_saques_mensais: int = 4): # NOVO: Limite de saques gratuitos mensais
        super().__init__(numero, cliente)
        self._limite = limite
        self._limite_saques_diarios = limite_saques_diarios
        self._limite_saques_mensais = limite_saques_mensais
        
    def sacar(self, valor):
        hoje = datetime.now().date()
        mes_atual = datetime.now().month
        
        # 1. Checa Limite Diário (Quantidade)
        saques_do_dia = [
            transacao for transacao in self.historico.transacoes
            if transacao['tipo'] == "Saque" and 
               datetime.strptime(transacao['data'], "%d-%m-%Y %H:%M:%S").date() == hoje
        ]
        numero_saques_diarios = len(saques_do_dia)

        # 2. Checa Limite Mensal (Quantidade)
        saques_do_mes = [
            transacao for transacao in self.historico.transacoes
            if transacao['tipo'] == "Saque" and 
               datetime.strptime(transacao['data'], "%d-%m-%Y %H:%M:%S").month == mes_atual
        ]
        numero_saques_mensais = len(saques_do_mes)
        
        # Lógicas de validação
        excedeu_limite_valor = valor > self._limite
        excedeu_limite_diario_qtde = numero_saques_diarios >= self._limite_saques_diarios
        excedeu_limite_mensal_qtde = numero_saques_mensais >= self._limite_saques_mensais
        
        # Ordem de prioridade de falha:

        if excedeu_limite_diario_qtde:
            print(f"\n@@@ Operação falhou! Número máximo de {self._limite_saques_diarios} saques DIÁRIOS atingido. @@@")
            return False 

        elif excedeu_limite_mensal_qtde:
            # Note que este é o limite de saques GRATUITOS, após este limite, pode haver cobrança.
            print(f"\n@@@ Operação falhou! Número máximo de {self._limite_saques_mensais} saques MENSAIS (Gratuitos) atingido. @@@")
            return False
            
        elif excedeu_limite_valor:
            print(f"\n@@@ Operação falhou! O valor do saque excede o limite individual de R$ {self._limite:.2f}. @@@")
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
            Limite Saque/Op:\t R$ {self._limite:.2f}
            Limites Qtd:\t {self._limite_saques_diarios} Saques/Dia | {self._limite_saques_mensais} Saques/Mês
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
    def __init__(self, valor: float):
        super().__init__(valor)
        
    def registrar(self, conta):
        """Registra o depósito na conta e no histórico."""
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)
            print(f"\n=== Depósito de R$ {self.valor:.2f} realizado com sucesso! ===")
            return True
        return False
    
class Saque(Transacao):
    def __init__(self, valor: float):
        super().__init__(valor)
        
    def registrar(self, conta):
        """Registra o saque na conta e no histórico."""
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)
            return True
        return False

# ----------------------------------------------------------------------------------
# FUNÇÕES DE INTERFACE (Corrigidas e Completas)
# ----------------------------------------------------------------------------------

def menu():
    # Usando textwrap.dedent para melhor formatação do menu
    menu_texto = """\n
    ========== MENU =========
    [d]\tDepositar
    [s]\tSacar
    [e]\tExtrato
    [nc]\tNova Conta
    [lc]\tListar Contas
    [nu]\tNovo Usuário
    [q]\tSair
    =========================
    ==> """
    return input(textwrap.dedent(menu_texto)).lower()
    
def filtrar_cliente(cpf, clientes):
    # CORRIGIDO: Tipos e lógica
    cpf_limpo = cpf.replace('.', '').replace('-', '')
    clientes_filtrados = [cliente for cliente in clientes if isinstance(cliente, PessoaFisica) and cliente.cpf == cpf_limpo]
    return clientes_filtrados[0] if clientes_filtrados else None

def recuperar_conta_cliente(cliente):
    # CORRIGIDO: Tipos e lógica
    if not cliente.contas:
        print("\n@@@ Cliente não possui conta! @@@")
        return None
    
    return cliente.contas[0]

def criar_novo_usuario(clientes):
    cpf = input("Informe o CPF (somente números): ")
    if filtrar_cliente(cpf, clientes):
        print("\n@@@ Já existe cliente com este CPF! @@@")
        return
        
    nome = input("Informe o nome completo: ")
    data_nascimento_str = input("Informe a data de nascimento (dd-mm-aaaa): ")
    try:
        data_nascimento = datetime.strptime(data_nascimento_str, "%d-%m-%Y")
    except ValueError:
        print("\n@@@ Formato de data de nascimento inválido! @@@")
        return
        
    endereco = input("Informe o endereço (logradouro, nro - bairro - cidade/sigla estado): ")
    
    novo_cliente = PessoaFisica(nome=nome, data_nascimento=data_nascimento, cpf=cpf, endereco=endereco)
    clientes.append(novo_cliente)
    print("\n=== Cliente criado com sucesso! ===")


def criar_nova_conta(numero_conta, clientes, contas):
    cpf = input("Informe o CPF do cliente (somente números): ")
    cliente = filtrar_cliente(cpf, clientes)
    
    if not cliente:
        print("\n@@@ Cliente não encontrado, fluxo de criação de conta encerrado! @@@")
        return
        
    conta = ContaCorrente.nova_conta(cliente=cliente, numero=numero_conta)
    contas.append(conta)
    cliente.adicionar_conta(conta)
    
    print(f"\n=== Conta {Conta.AGENCIA}-{numero_conta} criada com sucesso! ===")
    
def listar_contas(contas):
    if not contas:
        print("\n@@@ Não há contas cadastradas. @@@")
        return
        
    for conta in contas:
        # Usa o método __str__ customizado para imprimir os detalhes da conta
        print("=" * 100)
        print(textwrap.dedent(str(conta)))
    
def depositar(clientes):
    cpf = input("Informe o CPF do cliente (somente números): ")
    cliente = filtrar_cliente(cpf, clientes)
    
    if not cliente:
        print("\n@@@ Cliente não encontrado! @@@")
        return
    
    valor = float(input("Informe o valor do Depósito: "))
    transacao = Deposito(valor)
    
    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return 
        
    cliente.realizar_transacao(conta, transacao)
    
def sacar(clientes):
    cpf = input("Informe o CPF do cliente (somente números): ")
    cliente = filtrar_cliente(cpf, clientes)
    
    if not cliente:
        print("\n@@@ Cliente não encontrado! @@@")
        return
    
    valor = float(input("Informe o valor do Saque: "))
    transacao = Saque(valor)
    
    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return # Encerrar se não houver conta
    
    cliente.realizar_transacao(conta, transacao)

def exibir_extrato(clientes):
    cpf = input("Informe o CPF do cliente (somente números): ")
    cliente = filtrar_cliente(cpf, clientes)
    
    if not cliente:
        print("\n@@@ Cliente não encontrado! @@@")
        return
        
    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return # Encerrar se não houver conta
        
    print(f"\nSaldo:\t\t R$ {conta.saldo:.2f}")
    conta.historico.imprimir()

def main():
    # Inicializa as listas de clientes e contas
    clientes = []
    contas = []
    numero_conta = 1

    while True:
        opcao = menu()
        
        if opcao == "d":
            depositar(clientes)
            
        elif opcao == "s":
            sacar(clientes)
            
        elif opcao == "e":
            exibir_extrato(clientes)
            
        elif opcao == "nu":
            criar_novo_usuario(clientes)
            
        elif opcao == "nc":
            criar_nova_conta(numero_conta, clientes, contas)
            # Incrementa o número da conta apenas se a criação for bem-sucedida
            if clientes and filtrar_cliente(input("Confirme o CPF para incrementar conta: "), clientes):
                 numero_conta += 1

        elif opcao == "lc":
            listar_contas(contas)
            
        elif opcao == "q":
            print("\nObrigado por utilizar nosso sistema bancário. Até logo!")
            break
            
        else:
            print("\n@@@ Operação inválida, por favor selecione novamente a operação desejada. @@@")

# Executa a função principal
if __name__ == "__main__":
    main()