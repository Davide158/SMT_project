from z3 import *
#Componenti del gruppo per il progetto:Davide Pintau 60/73/65346
def print_solution(model, numbers, length, indices, operators, results, distance):
    # Recupero l'indice del primo numero scelto
    start_index = model[indices[0]].as_long()
    print(f"Initial number: {numbers[start_index]}")
    
    for i in range(length - 1):
        # Recupero i valori dal modello usando nomi chiari
        op_id = model[operators[i]].as_long()
        next_index = model[indices[i+1]].as_long()
        result_value = model[results[i+1]].as_long()

        symbol = ""
        if op_id == 0: symbol = "+"
        if op_id == 1: symbol = "-"
        if op_id == 2: symbol = "*"
        if op_id == 3: symbol = "/"
        
        number_used = numbers[next_index]
        print(f"Step {i+1}: operation {symbol} with number {number_used} -> result {result_value}")
        
    final_value = model[results[-1]].as_long()
    print(f"Final number: {final_value}")
    print(f"Distance from goal: {distance}")

def CountingStrategy(numbers, goal):
    
    if len(numbers) != 6:
        print("Error: You must provide exactly 6 numbers.")
        return
    print(f"\nSolving for inputs: {numbers}, Goal: {goal}")

    best_solution = None 

    # Itero sulla lunghezza della sequenza in maniera da 
    # trovare le soluzioni partendo che usa meno numeri possibile
    for length in range(1, 7):
        
        solver = Solver()
        
        # Definizione indici per Z3
        indices = [Int(f'index_{j}') for j in range(length)]
        operators = [Int(f'op_{j}') for j in range(length - 1)] if length > 1 else []
        results = [Int(f'result_{j}') for j in range(length)]

        # vincoli
        solver.add(Distinct(indices))
        for idx in indices: 
            solver.add(idx >= 0, idx < 6)
        for op in operators: 
            solver.add(op >= 0, op <= 3)

        # Funzione che serve per collegare l'indice Z3 al valore reale nella lista Python
        def get_number_value(z3_index):
            val = numbers[0]
            for k in range(1, 6):
                val = If(z3_index == k, numbers[k], val)
            return val
        solver.add(results[0] == get_number_value(indices[0]))
        #Definizione della relazione di transizione, calcolo il valore dello stato successivo in base all'operatore
        for i in range(length - 1):
            current_value = results[i]
            next_value = results[i+1]
            op_variable = operators[i]
            operand_value = get_number_value(indices[i+1])
            #Definizione della logica per calcolare il prossimo valore
            solver.add(If(op_variable == 0, next_value == current_value + operand_value,      
                  If(op_variable == 1, next_value == current_value - operand_value,      
                  If(op_variable == 2, next_value == current_value * operand_value,      
                     And(operand_value != 0, current_value % operand_value == 0, next_value == current_value / operand_value)
                  ))))
        distance_var = Int('distance')
        final_result = results[-1]
        # Calcolo distanza 
        solver.add(If(final_result > goal, 
                      distance_var == final_result - goal, 
                      distance_var == goal - final_result))
        
        while solver.check() == sat:
            model = solver.model()
            current_distance = model[distance_var].as_long()
            
            # Se trova la soluzione
            if current_distance == 0:
                print_solution(model, numbers, length, indices, operators, results, 0)
                return 

            # Se trovo una soluzione migliore della precedente globale, la salviamo
            
            if best_solution is None or current_distance < best_solution[0]:
                best_solution = (current_distance, model, length, indices, operators, results)
            
            # Aggiungo vincolo per cercare una distanza minore nel prossimo ciclo
            solver.add(distance_var < current_distance)


    if best_solution:
        print("(Best approximation found)")
        dist, mod, l, idxs, ops, res = best_solution
        print_solution(mod, numbers, l, idxs, ops, res, dist)
    else:
        print("No solution found.")

CountingStrategy([1, 3, 5, 8, 10, 50], 462)