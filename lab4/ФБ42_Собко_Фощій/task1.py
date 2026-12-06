from common import generate_prime, print_trace, print_candidates, save

p, log, trace = generate_prime()

print("Завдання 1. Генерація простого числа")
print_candidates(log)

print("\np =", p)
print("Довжина:", p.bit_length(), "біт")
print("Відхилено:", sum(not ok for _, ok, _ in log))
print("\nПроміжні результати Міллера-Рабіна:")
print_trace(trace)
save("task1.json", {"p": p, "candidates": log, "trace": trace})