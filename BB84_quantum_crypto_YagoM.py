import numpy as np # type: ignore
from qiskit import QuantumCircuit, transpile # type: ignore
from qiskit_aer import AerSimulator # type: ignore
import matplotlib.pyplot as plt # type: ignore



# Función para crear circuito para un bit
def crear_circuito_BB84(bit, alice_base, bob_base, eve_base=None):
    qc = QuantumCircuit(1,1)

    # Alice codifica el bit en su base
    if bit == 1:
        qc.x(0)
    if alice_base == 'X':
        qc.h(0)

    # Eve intercepta el bit
    if eve_base:
        if eve_base == 'X':
            qc.h(0)
        qc.measure(0,0)      # Eve mide el bit
        qc.reset(0)          
        if eve_base == 'X':
            qc.h(0)

    # Bob mide el bit
    if bob_base == 'X':
        qc.h(0)
    qc.measure(0,0)          

    return qc




def simular_BB84(N=20, hay_eve=True, mostrar=True, mostrar_c=False):
    
    # Bits y Bases de Alice
    alice_bits = np.random.randint(2, size=N)          # 0 o 1
    alice_bases = np.random.choice(['Z','X'], size=N)  # bases de Alice (Z o X)

    # Bases de Bob
    bob_bases = np.random.choice(['Z','X'], size=N)

    # Bases de Eve
    if hay_eve:
        eve_bases = np.random.choice(['Z','X'], size=N)
    else:
        eve_bases = [None]*N


    # Simular todos los qubits
    simulador = AerSimulator()
    bob_resultados = []

    for i in range(N):
        qc = crear_circuito_BB84(alice_bits[i], alice_bases[i], bob_bases[i], eve_bases[i])
        if(mostrar_c):
            qc.draw('mpl')
            plt.show()
        t_qc = transpile(qc, simulador)
        result = simulador.run(t_qc, shots=1).result()
        counts = result.get_counts()
        measured_bit = int(list(counts.keys())[0])
        bob_resultados.append(measured_bit)

    bob_resultados = np.array(bob_resultados)

    # Reconciliación de la Key
    key_indices = [i for i in range(N) if alice_bases[i]==bob_bases[i]]
    alice_key = alice_bits[key_indices]            # La key de Alice y Bob está formada por los bits cuyas bases coinciden en la selección aleatoria
    bob_key = bob_resultados[key_indices]          # Si Eve ha interferido, las keys pueden ser diferentes

    # QBER (Quantum Bit Error Rate)
    errors = sum(alice_key != bob_key)
    qber = errors/len(alice_key) if len(alice_key) > 0 else 0


    # Mostrar resultados
    if(mostrar):
        print("#######################################")
        print("#######################################")
        print("Alice bits:       ", alice_bits)
        print("Alice bases:      ", alice_bases)
        print("Bob bases:        ", bob_bases)
        if hay_eve:
            print("Eve bases:        ", eve_bases)
        print("Bob resultados:   ", bob_resultados)
        print("Alice key:        ", alice_key)
        print("Bob key:          ", bob_key)
        print("Tamaño key:       ", len(alice_key))
        print("Número de errores:", errors)
        print("QBER:             ", qber)
        print("Key utilizable:", qber < 0.1)
        print("#######################################")
        print("#######################################")

    return {
        'alice_bits': alice_bits,
        'alice_bases': alice_bases,
        'bob_bases': bob_bases,
        'eve_bases': eve_bases,
        'bob_resultados': bob_resultados,
        'alice_key': alice_key,
        'bob_key': bob_key,
        'qber': qber
    }





#------------------------------ EXPERIMENTACIÓN




# Simulación de 30 qubits sin Eve
#res = simular_BB84(N=30, hay_eve=False)

# Simulación de 50 qubits con Eve
#res = simular_BB84(N=50, hay_eve=True)



def experimento_qber(N=100, repeticiones=10):
    qber_sin_eve = []
    qber_con_eve = []

    for _ in range(repeticiones):
        res_sin = simular_BB84(N=N, hay_eve=False, mostrar=False)
        res_con = simular_BB84(N=N, hay_eve=True, mostrar=False)

        qber_sin_eve.append(res_sin['qber'])
        qber_con_eve.append(res_con['qber'])

    return qber_sin_eve, qber_con_eve


qber_sin_eve, qber_con_eve = experimento_qber()

media_sin_eve = np.mean(qber_sin_eve)
media_con_eve = np.mean(qber_con_eve)

print("QBER sin Eve:", qber_sin_eve)
print("QBER con Eve:", qber_con_eve)
print("Media QBER sin Eve:", media_sin_eve)
print("Media QBER con Eve:", media_con_eve)

plt.figure()
plt.plot(qber_sin_eve, marker='o', label='Sin Eve')
plt.plot(qber_con_eve, marker='s', label='Con Eve')
plt.axhline(0.1, linestyle='--', label='Umbral de aceptación (10%)')

plt.xlabel("Repeticiones")
plt.ylabel("QBER")
plt.title("Comparación del QBER en BB84 (N = 100)")
plt.legend()
plt.grid(True)
plt.show()





