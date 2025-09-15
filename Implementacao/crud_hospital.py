from mongoengine import Document, StringField, DateField, ListField, EmbeddedDocument, EmbeddedDocumentField, connect
from datetime import datetime

connect(
    db="Hospitais",           
    host="localhost",
    port=27017,
)

class Medico(EmbeddedDocument):
    nome = StringField(required = True, max_length=70)
    especialidade = StringField(required = True, max_length= 50)

    def __str__(self):
        return f"{self.nome} {self.especialidade}"
    
class Paciente(EmbeddedDocument):
    nome = StringField(required = True, max_length=70)
    dataNascimento =  DateField(required=True)
    diagnostico = StringField(required = True, max_length= 100)
    medicos = ListField(EmbeddedDocumentField(Medico))

    def __str__(self):
        return f"{self.nome} {self.dataNascimento} {self.diagnostico}"
    
class Enfermaria(EmbeddedDocument):
    setor = StringField(required = True, max_length=50)
    pacientes = ListField(EmbeddedDocumentField(Paciente))

    def __str__(self):
        return f"{self.setor}"
    
class Hospital(Document):
    nome = StringField(required = True, max_length=100)
    cidade = StringField(required = True, max_length=100)
    enfermarias = ListField(EmbeddedDocumentField(Enfermaria))
    medicos = ListField(EmbeddedDocumentField(Medico))

    def __str__(self):
        return f"{self.nome} {self.cidade}"

          
def criar_hosital():
    nome = input("Nome do hospital: ")
    cidade = input("Cidade: ")
    hospital = Hospital(nome=nome, cidade=cidade, enfermarias=[], medicos=[])
    hospital.save()
    print(f"'{nome}' criado com sucesso!")

def criar_enfermaria():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return
    setor = input("Setor da enfermaria: ")
    enfermaria = Enfermaria(setor=setor, pacientes=[])
    hospital.enfermarias.append(enfermaria)
    hospital.save()
    print(f" Enfermaria '{setor}' adicionado ao hospital {hospital.nome}!")

def criar_paciente():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return
    listar_enfermarias()
    setor_enfermaria = input("Digite o nome da enfermaria que o paciente vai pertencer: ")
    enfermaria = None
    for e in hospital.enfermarias:
        if e.setor == setor_enfermaria:
            enfermaria = e
            break
    nome = input("Nome do paciente: ")
    dataNasc_str = input("Data de nascimento (AAAA-MM-DD):  ")
    try:
        dataNasc = datetime.strptime(dataNasc_str, "%Y-%m-%d").date()
    except ValueError:
        print("Formato invalido! Use AAAA-MM-DD")
        dataNasc = None
    diagnostico = input("Diagnostico: ")
    print("\nMédicos disponíveis no hospital:")
    for m in hospital.medicos:
        print(f"- {m.nome} ({m.especialidade})")

    medicos_paciente = []
    while True:
        nome_medico = input("Digite o nome do médico para vincular (ou ENTER para parar): ")
        if not nome_medico:
            break
        medico = next((m for m in hospital.medicos if m.nome == nome_medico), None)
        if medico:
            medicos_paciente.append(medico)
        else:
            print("Médico não encontrado!")
    paciente = Paciente(nome=nome, dataNascimento=dataNasc, diagnostico=diagnostico, medicos=medicos_paciente)
    enfermaria.pacientes.append(paciente)
    hospital.save()

def criar_medico():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return

    nome = input("Nome do médico: ")
    especialidade = input("Especialidade: ")

    medico = Medico(nome=nome, especialidade=especialidade)
    hospital.medicos.append(medico)
    hospital.save()

    print(f"Médico '{nome}' ({especialidade}) adicionado com sucesso ao hospital '{hospital.nome}'!")

def listar_hospital():
    print("\n Lista de hospitais: ")
    for hospital in Hospital.objects:
        print(f"- {hospital.nome}")

def listar_enfermarias():
    print("\nLista de enfermarias: ")
    for hospital in Hospital.objects:
        print(f"\nHospital: {hospital.nome}")
        if not hospital.enfermarias:
            print("Nenhuma enfermaria cadastrada.")
            continue
        for enfermaria in hospital.enfermarias:
            print(f"Setor: {enfermaria.setor} | {len(enfermaria.pacientes)} pacientes")

def listar_pacientes():
    print("\nLista de pacientes:")
    for hospital in Hospital.objects:
        print(f"\nHospital: {hospital.nome}")
        if not hospital.enfermarias:
            print("  Nenhuma enfermaria cadastrada.")
            continue
        for enfermaria in hospital.enfermarias:
            print(f"  Enfermaria: {enfermaria.setor}")
            if not enfermaria.pacientes:
                print("    Nenhum paciente cadastrado.")
                continue
            for paciente in enfermaria.pacientes:
                if paciente.medicos:
                    medicos_str = ", ".join([f"{m.nome} ({m.especialidade})" for m in paciente.medicos])
                else:
                    medicos_str = "Nenhum medico associado"
                print(f"    Paciente: {paciente.nome} | Nascimento: {paciente.dataNascimento} | Diagnóstico: {paciente.diagnostico} | Medico: {medicos_str}")

def listar_medicos():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital para listar os médicos: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return

    if not hospital.medicos:
        print(f"Não há médicos cadastrados no hospital '{hospital.nome}'.")
        return

    print(f"\nMédicos do hospital '{hospital.nome}':")
    for medico in hospital.medicos:
        print(f" Nome: {medico.nome} | Especialidade: {medico.especialidade}")

def atualizar_hospital():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital a ser atualizado: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return
    while True:
        print("\n MENU DE ALTERACAO DE HOSPITAL ")
        print("1 - ALTERAR NOME")
        print("2 - ALTERAR CIDADE")
        print("0 - CANCELAR")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            novo_nome = input(f"Novo nome para '{hospital.nome}': ")
            hospital.nome = novo_nome
            hospital.save()
            print(f"✅ Nome do hospital atualizado para {novo_nome}!")
        elif opcao == "2":
            nova_cidade = input(f"Nova cidade para '{hospital.nome}': ")
            hospital.cidade = nova_cidade
            hospital.save()
            print(f" Cidade do hospital atualizada para {nova_cidade}!")
        elif opcao == "0":
            print("Cancelando...")
            break
        else:
            print("Opção inválida! Tente novamente.")

def atualizar_enfermaria():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital da enfermaria: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return
    listar_enfermarias()
    setor_enfermaria = input("Digite o nome da enfermaria que deseja atualizar: ")
    enfermaria = None
    for e in hospital.enfermarias:
        if e.setor == setor_enfermaria:
            enfermaria = e
            break
    while True:
        print(f"\n MENU DE ALTERAÇÃO DE ENFERMARIA ")
        print("1 - ALTERAR SETOR")
        print("0 - CANCELAR")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            novo_setor = input(f"Novo nome para '{enfermaria.setor}': ")
            enfermaria.setor = novo_setor
            hospital.save()
            print(f"✅ Setor da enfermaria atualizado para {novo_setor}!")
        elif opcao == "0":
            print("Cancelando...")
            break
        else:
            print("Opção inválida! Tente novamente.")

def atualizar_paciente():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital do paciente: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return

    listar_enfermarias()
    setor_enfermaria = input("Digite o nome da enfermaria do paciente: ")
    enfermaria = None
    for e in hospital.enfermarias:
        if e.setor == setor_enfermaria:
            enfermaria = e
            break
    if not enfermaria:
        print("Enfermaria não encontrada!")
        return

    listar_pacientes()
    nome_paciente = input("Digite o nome do paciente que deseja atualizar: ")
    paciente = None
    for p in enfermaria.pacientes:
        if p.nome == nome_paciente:
            paciente = p
            break
    if not paciente:
        print("Paciente não encontrado!")
        return

    while True:
        print(f"\n=== MENU DE ALTERAÇÃO DE PACIENTE ===")
        print("1 - ALTERAR NOME")
        print("2 - ALTERAR DATA DE NASCIMENTO")
        print("3 - ALTERAR DIAGNÓSTICO")
        print("0 - CANCELAR")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            novo_nome = input(f"Novo nome para '{paciente.nome}': ")
            paciente.nome = novo_nome
            hospital.save()
            print(f"✅ Nome do paciente atualizado para {novo_nome}!")
        elif opcao == "2":
            nova_data = input(f"Nova data de nascimento para '{paciente.nome}' (AAAA-MM-DD): ")
            try:
                paciente.dataNascimento = datetime.strptime(nova_data, "%Y-%m-%d").date()
                hospital.save()
                print(f"✅ Data de nascimento atualizada para {paciente.dataNascimento}!")
            except ValueError:
                print("Formato inválido! Use AAAA-MM-DD.")
        elif opcao == "3":
            novo_diag = input(f"Novo diagnóstico para '{paciente.nome}': ")
            paciente.diagnostico = novo_diag
            hospital.save()
            print(f"✅ Diagnóstico atualizado para {novo_diag}!")
        elif opcao == "0":
            print("Cancelando...")
            break
        else:
            print("Opção inválida! Tente novamente.")

def atualizar_medico():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital do médico: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return

    if not hospital.medicos:
        print(f"Não há médicos cadastrados no hospital '{hospital.nome}'.")
        return

    print(f"\nMédicos do hospital '{hospital.nome}':")
    for m in hospital.medicos:
        print(f" Nome: {m.nome} | Especialidade: {m.especialidade}")

    nome_medico = input("Digite o nome do médico que deseja atualizar: ")

    medico = None
    for m in hospital.medicos:
        if m.nome == nome_medico:
            medico = m
            break

    if not medico:
        print("Médico não encontrado!")
        return

    print("\nDigite os novos dados (pressione Enter para manter o valor atual):")
    novo_nome = input(f"Nome [{medico.nome}]: ") or medico.nome
    nova_especialidade = input(f"Especialidade [{medico.especialidade}]: ") or medico.especialidade

    medico.nome = novo_nome
    medico.especialidade = nova_especialidade

    hospital.save()
    print(f"Médico '{medico.nome}' atualizado com sucesso!")

def deletar_hospital():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital a ser deletado: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital nao encontrado")
        return
    hospital.delete()
    print(f"'{nome_hospital}' deletado com sucesso!")

def deletar_enfermaria():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital da enfermaria: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return

    listar_enfermarias()
    setor_enfermaria = input("Digite o nome da enfermaria que deseja deletar: ")

    enfermaria = None
    for e in hospital.enfermarias:
        if e.setor == setor_enfermaria:
            enfermaria = e
            break

    hospital.enfermarias.remove(enfermaria)
    hospital.save()
    print(f"Enfermaria '{setor_enfermaria}' deletada com sucesso do hospital '{hospital.nome}'!")

def deletar_paciente():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital do paciente: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return

    listar_enfermarias()
    setor_enfermaria = input("Digite o nome da enfermaria do paciente: ")

    enfermaria = None
    for e in hospital.enfermarias:
        if e.setor == setor_enfermaria:
            enfermaria = e
            break
    if not enfermaria:
        print("Enfermaria não encontrada!")
        return

    listar_pacientes()
    nome_paciente = input("Digite o nome do paciente que deseja deletar: ")

    paciente = None
    for p in enfermaria.pacientes:
        if p.nome == nome_paciente:
            paciente = p
            break
    if not paciente:
        print("Paciente não encontrado!")
        return

    enfermaria.pacientes.remove(paciente)
    hospital.save()
    print(f"Paciente '{nome_paciente}' deletado com sucesso da enfermaria '{enfermaria.setor}' no hospital '{hospital.nome}'!")

def deletar_medico():
    listar_hospital()
    nome_hospital = input("Digite o nome do hospital do médico: ")
    hospital = Hospital.objects(nome=nome_hospital).first()
    if not hospital:
        print("Hospital não encontrado!")
        return

    if not hospital.medicos:
        print(f"Não há médicos cadastrados no hospital '{hospital.nome}'.")
        return

    print(f"\nMédicos do hospital '{hospital.nome}':")
    for m in hospital.medicos:
        print(f" Nome: {m.nome} | Especialidade: {m.especialidade}")

    nome_medico = input("Digite o nome do médico que deseja deletar: ")

    medico = None
    for m in hospital.medicos:
        if m.nome == nome_medico:
            medico = m
            break

    if not medico:
        print("Médico não encontrado!")
        return

    hospital.medicos.remove(medico)
    hospital.save()
    print(f"Médico '{medico.nome}' deletado com sucesso do hospital '{hospital.nome}'!")

def consultas():
    while True:
        print("\n=== CONSULTAS ===")
        print("1 - Quantidade total de hospitais")
        print("2 - Quantidade total de médicos")
        print("3 - Quantidade total de pacientes")
        print("4 - Quantidade de enfermarias por hospital")
        print("5 - Médicos agrupados por especialidade")
        print("6 - Quantidade de pacientes por médico")
        print("7 - Listar pacientes sem médico vinculado")
        print("0 - Voltar")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            total = Hospital.objects.count()
            print(f"\n Total de hospitais cadastrados: {total}")

        elif opcao == "2":
            total = sum(len(h.medicos) for h in Hospital.objects)
            print(f"\n Total de médicos cadastrados: {total}")

        elif opcao == "3":
            total = 0
            for h in Hospital.objects:
                for e in h.enfermarias:
                    total += len(e.pacientes)
            print(f"\n Total de pacientes cadastrados: {total}")

        elif opcao == "4":
            for h in Hospital.objects:
                print(f"\n {h.nome} ({h.cidade}) → {len(h.enfermarias)} enfermarias")

        elif opcao == "5":
            especialidades = {}
            for h in Hospital.objects:
                for m in h.medicos:
                    especialidades[m.especialidade] = especialidades.get(m.especialidade, 0) + 1
            print("\n Médicos por especialidade:")
            for esp, qtd in especialidades.items():
                print(f" - {esp}: {qtd}")

        elif opcao == "6":
            medico_pacientes = {}
            for h in Hospital.objects:
                for e in h.enfermarias:
                    for p in e.pacientes:
                        for m in p.medicos:
                            medico_pacientes[m.nome] = medico_pacientes.get(m.nome, 0) + 1
            print("\n Quantidade de pacientes por médico:")
            for nome, qtd in medico_pacientes.items():
                print(f" - {nome}: {qtd} pacientes")

        elif opcao == "7":
            print("\n Pacientes sem médico vinculado:")
            for h in Hospital.objects:
                for e in h.enfermarias:
                    for p in e.pacientes:
                        if not p.medicos:
                            print(f" - {p.nome} (Hospital: {h.nome}, Enfermaria: {e.setor})")

        elif opcao == "0":
            break
        else:
            print("Opção inválida! Tente novamente.")

def menu():
    while True:
        print("\n=== MENU PRINCIPAL ===")
        print("1 - Criar")
        print("2 - Listar")
        print("3 - Atualizar")
        print("4 - Deletar")
        print("5 - Consultas")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            print("\n=== CRIAR ===")
            print("1 - Hospital")
            print("2 - Enfermaria")
            print("3 - Paciente")
            print("4 - Médico")
            sub = input("Escolha uma opção: ")
            if sub == "1":
                criar_hosital()
            elif sub == "2":
                criar_enfermaria()
            elif sub == "3":
                criar_paciente()
            elif sub == "4":
                criar_medico()
            else:
                print("Opção inválida!")

        elif opcao == "2":
            print("\n=== LISTAR ===")
            print("1 - Hospital")
            print("2 - Enfermaria")
            print("3 - Paciente")
            print("4 - Médico")
            sub = input("Escolha uma opção: ")
            if sub == "1":
                listar_hospital()
            elif sub == "2":
                listar_enfermarias()
            elif sub == "3":
                listar_pacientes()
            elif sub == "4":
                listar_medicos()
            else:
                print("Opção inválida!")

        elif opcao == "3":
            print("\n=== ATUALIZAR ===")
            print("1 - Hospital")
            print("2 - Enfermaria")
            print("3 - Paciente")
            print("4 - Médico")
            sub = input("Escolha uma opção: ")
            if sub == "1":
                atualizar_hospital()
            elif sub == "2":
                atualizar_enfermaria()
            elif sub == "3":
                atualizar_paciente()
            elif sub == "4":
                atualizar_medico()
            else:
                print("Opção inválida!")

        elif opcao == "4":
            print("\n=== DELETAR ===")
            print("1 - Hospital")
            print("2 - Enfermaria")
            print("3 - Paciente")
            print("4 - Médico")
            sub = input("Escolha uma opção: ")
            if sub == "1":
                deletar_hospital()
            elif sub == "2":
                deletar_enfermaria()
            elif sub == "3":
                deletar_paciente()
            elif sub == "4":
                deletar_medico()
            else:
                print("Opção inválida!")
        elif opcao == "5":
            consultas()
        elif opcao == "0":
            print("Saindo da aplicação...")
            break
        else:
            print("Opção inválida! Tente novamente.")

if __name__ == "__main__":
    menu()