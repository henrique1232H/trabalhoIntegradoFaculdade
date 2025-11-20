import sqlite3
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import phonenumbers



def createTable():
    
    conn = sqlite3.connect("clinica_vida.db");
    cursor = conn.cursor();

    create_table = """
    CREATE TABLE IF NOT EXISTS clinica (
        id_paciente INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        telephone TEXT
    )
    """

    cursor.execute(create_table)

    return [cursor, conn]

(cursor, conn) = createTable();

def dotted():
    print("----------------------------------------------------------------------------------------------")

print("Bem vindo a clínica!");

def menu():
    print("Veja todas as opções:");
    dotted()
    print("1- Cadastrar paciente.");
    print("2- Ver estatísticas.");
    print("3- Buscar paciente.");
    print('4- Listar todos os pacientes.')
    print("5- Para fechar o Programa.")
    dotted()

menu()

def verify_telephone_if_valid(telephone):
    try:
        number_valid = phonenumbers.parse(telephone, "BR")
        if phonenumbers.is_valid_number(number_valid):
            return True

    except phonenumbers.NumberParseException:
        return False

def checkIfNumberAlreadyExists(telephone):
    number = cursor.execute('SELECT * FROM clinica WHERE telephone = (?)', (telephone,)).fetchone()
    return number

def selectAllPacients():
    pacients = cursor.execute('SELECT * FROM clinica').fetchall()
    return pacients

def dfPacients(sqlCommand):
    list_of_pacient = []

    for pacient in sqlCommand:
        objectPacient = {'name': pacient[1], 'age': pacient[2], 'telephone': pacient[3]}
        list_of_pacient.append(objectPacient)

    df_pacient = pd.DataFrame(list_of_pacient)

    return df_pacient


choose = int(input("Escolha uma opção: "))

while choose != 5:
    # Código para cadastrar pacientes.
    if choose == 1:
        print("Cadastro de pacientes");

        name = input('Nome do paciente:')
        age = int(input('Idade do paciente:'))
        telephone = input('Telefone do paciente com DDD:')

        telephoneFormat = telephone.replace(" ", "").replace("(", "").replace(")", "").replace("-", "")

        ddd = telephoneFormat[0] + telephoneFormat[1]

        try:
            formatNumber = telephoneFormat[2] + telephoneFormat[3] + telephoneFormat[4] + telephoneFormat[5] + telephoneFormat[6]
            formatNumber2 = telephoneFormat[7] + telephoneFormat[8] + telephoneFormat[9] + telephoneFormat[10]

            formatTotal = f"+55 ({ddd}) {formatNumber}-{formatNumber2}"

    
            verify_telephone_if_valid(formatTotal)
            checkNumber = checkIfNumberAlreadyExists(formatTotal);

            if checkNumber:
                print("Número de telefone já cadastrado. Por favor, verifique as informações fornecidas.")
            else:
                if name != "" and age > 0 and len(formatTotal) == 19:
                    cursor.execute('''
                        INSERT INTO clinica (name, age, telephone) VALUES (?, ?, ?)
                        ''', (name, age, formatTotal))
                    conn.commit()
                    print(f"O paciente {name} foi cadastrado com sucesso!")
                else:
                    print("Dados inválidos. Por favor, verifique as informações fornecidas.")
        except:
            print("Número de telefone inválido. Por favor, verifique as informações fornecidas.")

        dotted()

        
    if choose == 2:
        print("Estatísticas");


        command = selectAllPacients()
        
        df_pacient = dfPacients(command)
        
        oldest = df_pacient['age'].max()
        youngest = df_pacient['age'].min()
        average_age = df_pacient['age'].mean()

    
        pacient_oldest = df_pacient[df_pacient['age'] == oldest]
        pacient_youngest = df_pacient[df_pacient['age'] == youngest]

        fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(8, 8))

        axes = axes.flatten();

        axes[0].set_title('Maior e menor idade dos pacientes:')
        axes[0].bar(['Maior Idade', 'Menor Idade'], [oldest, youngest], color=['blue', 'green'])


        plt.show()
        print(f'O(a) paciente mais velho(a) se chama {pacient_oldest['name'].values[0]} tem {oldest} anos.')
        print(f'O(a) paciente mais novo(a) se chama {pacient_youngest['name'].values} tem {youngest} anos.')
        print(f'A média de idade dos pacientes é de {average_age} anos.')


        dotted()

    if choose == 3:
        print("Buscar paciente.");

        name = input("Digite o nome do paciente que deseja buscar: ")
        pacient_name = f'{name}%'

        checkIfExistsPacientWithTheSameName = cursor.execute('SELECT * FROM clinica WHERE name LIKE (?)', (pacient_name,)).fetchall()




        if len(checkIfExistsPacientWithTheSameName) > 1 and checkIfExistsPacientWithTheSameName:
            print(f'Foram encontrados {len(checkIfExistsPacientWithTheSameName)} pacientes com esse nome:')
            df_pacient = dfPacients(checkIfExistsPacientWithTheSameName)
            print(df_pacient)
        else:
            print("Paciente encontrado:")
            print(f'Nome do paciente: {checkIfExistsPacientWithTheSameName[0][1]}');
            print(f'Idade do paciente: {checkIfExistsPacientWithTheSameName[0][2]} anos.');
            print(f'Telefone do paciente: {checkIfExistsPacientWithTheSameName[0][3]}');

    if choose == 4:
        print("Ver todos os pacientes cadastrados.");

        command = selectAllPacients()
        df_pacient = dfPacients(command)

        if len(df_pacient) == 0:
            print("Ainda não existe um paciente cadastrado.")
            dotted()
        else:
            print(df_pacient)
            dotted()

    menu()
    choose = int(input("Escolha uma opção: "))

