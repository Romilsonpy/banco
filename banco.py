from datetime import datetime
import sys
import os

# ========== CONFIGURAÇÕES GLOBAIS ==========
AGENCIA = "0001"
usuarios = []  # Lista para armazenar dicionários de usuários
contas = []    # Lista para armazenar dicionários de contas
numero_conta_sequencial = 1

# Modo de teste online (simula entradas quando necessário)
MODO_ONLINE = True  # Ativa modo compatível com ambientes online


# ========== FUNÇÃO DE INPUT COMPATÍVEL COM AMBIENTES ONLINE ==========

def input_com_seguranca(prompt=""):
    """
    Função de input segura para ambientes online
    """
    try:
        return input(prompt)
    except EOFError:
        return ""  # Retorna vazio em caso de EOF


def obter_numero(prompt, minimo=0, maximo=None):
    """
    Obtém um número do usuário com validação
    """
    while True:
        try:
            valor_str = input_com_seguranca(prompt)
            if not valor_str:
                if minimo <= 0:
                    return 0
                print("❌ Entrada vazia! Tente novamente.")
                continue
            
            valor = int(valor_str)
            
            if valor < minimo:
                print(f"❌ Valor deve ser maior ou igual a {minimo}")
                continue
            
            if maximo is not None and valor > maximo:
                print(f"❌ Valor deve ser menor ou igual a {maximo}")
                continue
            
            return valor
        except ValueError:
            print("❌ Digite um número válido!")


def obter_float(prompt):
    """
    Obtém um número float do usuário com validação
    """
    while True:
        try:
            valor_str = input_com_seguranca(prompt)
            if not valor_str:
                print("❌ Valor não informado!")
                continue
            
            valor = float(valor_str)
            
            if valor <= 0:
                print("❌ Valor deve ser positivo!")
                continue
            
            return valor
        except ValueError:
            print("❌ Digite um valor numérico válido!")


def obter_texto(prompt, obrigatorio=True):
    """
    Obtém um texto do usuário
    """
    while True:
        texto = input_com_seguranca(prompt).strip()
        if obrigatorio and not texto:
            print("❌ Este campo é obrigatório!")
            continue
        return texto.upper() if texto else ""


# ========== FUNÇÕES DE OPERAÇÕES BANCÁRIAS ==========

def depositar(saldo, valor, extrato, /):  # positional only
    """
    Realiza operação de depósito
    """
    if valor > 0:
        saldo += valor
        extrato += f"Depósito: R$ {valor:.2f}\n"
        print(f"\n✅ Depósito de R$ {valor:.2f} realizado com sucesso!")
    else:
        print("\n❌ Operação falhou! O valor informado é inválido.")
    
    return saldo, extrato


def sacar(*, saldo, valor, extrato, limite, numero_saques):  # keyword only
    """
    Realiza operação de saque
    """
    excedeu_saldo = valor > saldo
    excedeu_limite = valor > limite
    excedeu_saques = numero_saques >= 3  # LIMITE_SAQUES = 3
    
    if excedeu_saldo:
        print("\n❌ Operação falhou! Você não tem saldo suficiente.")
    elif excedeu_limite:
        print(f"\n❌ Operação falhou! O valor do saque excede o limite de R$ {limite:.2f}.")
    elif excedeu_saques:
        print("\n❌ Operação falhou! Número máximo de saques (3) excedido.")
    elif valor > 0:
        saldo -= valor
        extrato += f"Saque: R$ {valor:.2f}\n"
        numero_saques += 1
        print(f"\n✅ Saque de R$ {valor:.2f} realizado com sucesso!")
    else:
        print("\n❌ Operação falhou! O valor informado é inválido.")
    
    return saldo, extrato, numero_saques


def exibir_extrato(saldo, /, *, extrato):  # positional only e keyword only
    """
    Exibe extrato da conta
    """
    print("\n" + "="*40)
    print("EXTRATO".center(40))
    print("="*40)
    
    if not extrato:
        print("Não foram realizadas movimentações.".center(40))
    else:
        print(extrato)
    
    print("-"*40)
    print(f"Saldo: R$ {saldo:.2f}".rjust(40))
    print("="*40)


# ========== FUNÇÕES DE CADASTRO ==========

def cadastrar_usuario():
    """
    Cadastra um novo usuário no sistema
    """
    print("\n" + "="*40)
    print("CADASTRO DE USUÁRIO".center(40))
    print("="*40)
    
    cpf = obter_texto("Digite o CPF (apenas números): ")
    if not cpf:
        return
    
    # Validar se CPF já existe
    for usuario in usuarios:
        if usuario['cpf'] == cpf:
            print("\n❌ Erro: Já existe um usuário cadastrado com este CPF!")
            return
    
    # Coletar dados do usuário
    nome = obter_texto("Digite o nome completo: ")
    if not nome:
        return
    
    # Validar data de nascimento
    while True:
        data_nasc = obter_texto("Digite a data de nascimento (DD/MM/AAAA): ")
        if not data_nasc:
            return
        try:
            datetime.strptime(data_nasc, "%d/%m/%Y")
            break
        except ValueError:
            print("❌ Data inválida! Use o formato DD/MM/AAAA")
    
    # Coletar endereço
    print("\n--- Endereço ---")
    logradouro = obter_texto("Logradouro: ")
    numero = obter_texto("Número: ")
    bairro = obter_texto("Bairro: ")
    cidade = obter_texto("Cidade: ")
    sigla_estado = obter_texto("Estado (sigla): ")
    
    if not all([logradouro, numero, bairro, cidade, sigla_estado]):
        print("❌ Cadastro cancelado. Endereço incompleto.")
        return
    
    endereco = f"{logradouro}, {numero} - {bairro} - {cidade}/{sigla_estado}"
    
    # Criar dicionário do usuário
    usuario = {
        'nome': nome,
        'data_nascimento': data_nasc,
        'cpf': cpf,
        'endereco': endereco
    }
    
    usuarios.append(usuario)
    print(f"\n✅ Usuário {nome} cadastrado com sucesso!")
    print(f"Total de usuários no sistema: {len(usuarios)}")


def cadastrar_conta_corrente():
    """
    Cadastra uma nova conta corrente para um usuário existente
    """
    global numero_conta_sequencial
    
    print("\n" + "="*40)
    print("CADASTRO DE CONTA CORRENTE".center(40))
    print("="*40)
    
    if not usuarios:
        print("\n❌ Nenhum usuário cadastrado! Cadastre um usuário primeiro.")
        print("Use a opção [1] - Novo Usuário")
        return
    
    # Listar usuários disponíveis
    print("\n--- Usuários disponíveis ---")
    for i, usuario in enumerate(usuarios, 1):
        print(f"{i}. {usuario['nome']} (CPF: {usuario['cpf']})")
    
    print(f"{len(usuarios)+1}. Cancelar")
    
    opcao = obter_numero("\nSelecione o usuário: ", 1, len(usuarios)+1)
    
    if opcao == len(usuarios)+1 or opcao == 0:
        print("❌ Cadastro cancelado.")
        return
    
    usuario_encontrado = usuarios[opcao-1]
    
    # Criar conta
    conta = {
        'agencia': AGENCIA,
        'numero_conta': numero_conta_sequencial,
        'usuario': usuario_encontrado,
        'saldo': 0,
        'extrato': "",
        'numero_saques': 0
    }
    
    contas.append(conta)
    
    print(f"\n✅ Conta corrente criada com sucesso!")
    print(f"Agência: {AGENCIA}")
    print(f"Número da conta: {numero_conta_sequencial}")
    print(f"Titular: {usuario_encontrado['nome']}")
    print(f"CPF: {usuario_encontrado['cpf']}")
    
    numero_conta_sequencial += 1
    print(f"Total de contas no sistema: {len(contas)}")


def listar_usuarios():
    """Lista todos os usuários cadastrados"""
    if not usuarios:
        print("\n❌ Nenhum usuário cadastrado.")
        return
    
    print("\n" + "="*40)
    print("LISTA DE USUÁRIOS".center(40))
    print("="*40)
    
    for i, usuario in enumerate(usuarios, 1):
        print(f"\n--- Usuário {i} ---")
        print(f"Nome: {usuario['nome']}")
        print(f"CPF: {usuario['cpf']}")
        print(f"Data Nasc.: {usuario['data_nascimento']}")
        print(f"Endereço: {usuario['endereco']}")


def listar_contas():
    """Lista todas as contas cadastradas"""
    if not contas:
        print("\n❌ Nenhuma conta cadastrada.")
        return
    
    print("\n" + "="*40)
    print("LISTA DE CONTAS".center(40))
    print("="*40)
    
    for i, conta in enumerate(contas, 1):
        print(f"\n--- Conta {i} ---")
        print(f"Agência: {conta['agencia']}")
        print(f"Nº Conta: {conta['numero_conta']}")
        print(f"Titular: {conta['usuario']['nome']}")
        print(f"CPF Titular: {conta['usuario']['cpf']}")
        print(f"Saldo: R$ {conta.get('saldo', 0):.2f}")


# ========== FUNÇÃO PARA SELECIONAR CONTA ==========

def selecionar_conta():
    """
    Permite ao usuário selecionar qual conta deseja usar
    """
    if not contas:
        print("\n❌ Nenhuma conta cadastrada no sistema!")
        print("Por favor, cadastre uma conta primeiro (opção 5).")
        return None
    
    print("\n" + "="*40)
    print("SELECIONE UMA CONTA".center(40))
    print("="*40)
    
    for i, conta in enumerate(contas, 1):
        print(f"{i}. Agência: {conta['agencia']} | Conta: {conta['numero_conta']} | Titular: {conta['usuario']['nome']}")
    
    print(f"{len(contas)+1}. Cancelar")
    
    opcao = obter_numero("\nDigite o número da conta: ", 1, len(contas)+1)
    
    if opcao == len(contas)+1 or opcao == 0:
        return None
    
    return opcao - 1  # retorna o índice


# ========== FUNÇÕES DE OPERAÇÕES COM CONTA SELECIONADA ==========

def operar_conta(indice_conta):
    """
    Menu de operações para a conta selecionada
    """
    conta = contas[indice_conta]
    
    # Carregar dados da conta
    saldo = conta.get('saldo', 0)
    extrato = conta.get('extrato', "")
    numero_saques = conta.get('numero_saques', 0)
    limite = 500
    
    print(f"\n✅ Operando na conta: {conta['usuario']['nome']} (Ag: {conta['agencia']} | Conta: {conta['numero_conta']})")
    
    while True:
        print("\n" + "-"*40)
        print("   OPERAÇÕES DA CONTA")
        print("-"*40)
        print("[1] Depositar")
        print("[2] Sacar")
        print("[3] Ver Extrato")
        print("[4] Voltar ao Menu Principal")
        print("-"*40)
        
        opcao = obter_numero("=> ", 1, 4)
        
        if opcao == 1:  # Depositar
            valor = obter_float("Informe o valor do depósito: R$ ")
            if valor:
                saldo, extrato = depositar(saldo, valor, extrato)
                # Salvar na conta
                conta['saldo'] = saldo
                conta['extrato'] = extrato
        
        elif opcao == 2:  # Sacar
            valor = obter_float("Informe o valor do saque: R$ ")
            if valor:
                saldo, extrato, numero_saques = sacar(
                    saldo=saldo,
                    valor=valor,
                    extrato=extrato,
                    limite=limite,
                    numero_saques=numero_saques
                )
                # Salvar na conta
                conta['saldo'] = saldo
                conta['extrato'] = extrato
                conta['numero_saques'] = numero_saques
        
        elif opcao == 3:  # Extrato
            exibir_extrato(saldo, extrato=extrato)
        
        elif opcao == 4:  # Voltar
            print("\n🔙 Voltando ao menu principal...")
            break
        
        # Mostrar status
        print(f"\n💳 Saques restantes hoje: {3 - numero_saques}")


# ========== FUNÇÃO PRINCIPAL COM MENU NUMÉRICO ==========

def main():
    """Função principal do sistema bancário"""
    
    # Limpar tela (funciona na maioria dos ambientes)
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("\n" + "="*50)
    print("🌟 BANCO PYTHON - SISTEMA BANCÁRIO 🌟".center(50))
    print("="*50)
    
    indice_conta = None
    
    while True:
        print("\n" + "="*50)
        print("   MENU PRINCIPAL")
        print("="*50)
        print("   📋 CADASTROS")
        print("   [1] Novo Usuário")
        print("   [2] Nova Conta")
        print("   [3] Listar Usuários")
        print("   [4] Listar Contas")
        print("\n   💰 OPERAÇÕES")
        print("   [5] Selecionar Conta")
        if indice_conta is not None:
            print("   [6] Operar na Conta Atual")
            print("   [7] Ver Conta Atual")
        print("\n   🚪 SAIR")
        print("   [0] Sair do Sistema")
        print("="*50)
        
        opcao = obter_numero("=> ", 0, 7 if indice_conta is not None else 5)
        
        if opcao == 0:
            print("\n👋 Obrigado por usar o Banco Python!")
            print("Volte sempre!")
            break
        
        elif opcao == 1:
            cadastrar_usuario()
        
        elif opcao == 2:
            cadastrar_conta_corrente()
        
        elif opcao == 3:
            listar_usuarios()
        
        elif opcao == 4:
            listar_contas()
        
        elif opcao == 5:
            indice_conta = selecionar_conta()
            if indice_conta is not None:
                conta = contas[indice_conta]
                print(f"\n✅ Conta selecionada: {conta['usuario']['nome']}")
        
        elif opcao == 6 and indice_conta is not None:
            operar_conta(indice_conta)
        
        elif opcao == 7 and indice_conta is not None:
            conta = contas[indice_conta]
            print("\n" + "="*40)
            print("CONTA ATUAL".center(40))
            print("="*40)
            print(f"Titular: {conta['usuario']['nome']}")
            print(f"CPF: {conta['usuario']['cpf']}")
            print(f"Agência: {conta['agencia']}")
            print(f"Número: {conta['numero_conta']}")
            print(f"Saldo: R$ {conta.get('saldo', 0):.2f}")
        
        else:
            print("\n❌ Opção inválida!")


# ========== EXECUÇÃO DO PROGRAMA ==========
if __name__ == "__main__":
    # Dados de exemplo para demonstração
    if MODO_ONLINE and len(usuarios) == 0:
        # Criar usuário exemplo
        usuario_exemplo = {
            'nome': 'JOÃO SILVA',
            'data_nascimento': '15/03/1990',
            'cpf': '12345678900',
            'endereco': 'Rua das Flores, 123 - Centro - São Paulo/SP'
        }
        usuarios.append(usuario_exemplo)
        
        # Criar conta exemplo
        conta_exemplo = {
            'agencia': AGENCIA,
            'numero_conta': 1,
            'usuario': usuario_exemplo,
            'saldo': 1250.50,
            'extrato': "Depósito: R$ 1000.00\nSaque: R$ 50.00\nDepósito: R$ 300.50\n",
            'numero_saques': 1
        }
        contas.append(conta_exemplo)
        global numero_conta_sequencial
        numero_conta_sequencial = 2
        
        print("\n📌 DADOS DE EXEMPLO CARREGADOS!")
        print("   Usuário: JOÃO SILVA (CPF: 12345678900)")
        print("   Conta: 0001-1 com saldo de R$ 1250.50")
        print("   Você pode usar estes dados para testar ou criar novos.")
        input("\n   Pressione ENTER para continuar...")
    
    # Executar programa principal
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrompido. Volte sempre!")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        print("Reinicie o programa para continuar.")