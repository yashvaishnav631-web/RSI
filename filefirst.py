import json
import random
import math
from datetime import datetime, timezone, timedelta

# Current IST Time
IST = timezone(timedelta(hours=5, minutes=30))
now_str = datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST")

BRAIN_FILE = "brain.json"
LOGS_FILE = "logs.json"

# --- THE EVALUATOR (Strict Grader) ---
# Yahan hum bot ko ek complex target function solve karne ka task de rahe hain.
# Jitna kam error, utna zyada score (max 100%).
def evaluate_weights(weights):
    total_error = 0.0
    # 50 random test points par test karo
    for i in range(1, 51):
        x = i / 10.0
        # Target formula jo bot ko khud seekhna hai (bina bataye)
        target = 3.5 * math.sin(x) + 1.2 * (x ** 2) - 4.0 * x + 2.5
        
        # Bot ki apni prediction
        w0, w1, w2, w3 = weights
        pred = w0 * math.sin(x) + w1 * (x ** 2) + w2 * x + w3
        total_error += abs(target - pred)
    
    avg_error = total_error / 50.0
    score = max(0.0, 100.0 - (avg_error * 2))
    return round(score, 4), round(avg_error, 4)

# --- LOAD CURRENT BRAIN ---
try:
    with open(BRAIN_FILE, "r") as f:
        brain = json.load(f)
except FileNotFoundError:
    brain = {
        "generation": 0,
        "weights": [0.0, 0.0, 0.0, 0.0],
        "best_score": 0.0,
        "best_error": 999.0
    }

current_gen = brain["generation"] + 1
best_weights = brain["weights"]
best_score, best_error = evaluate_weights(best_weights)

# --- SELF-IMPROVEMENT LOOP (100 Mutations per Cycle) ---
promoted = False
best_candidate_weights = best_weights
best_candidate_score = best_score
best_candidate_error = best_error

# Mutation step size score ke hisaab se apne aap chhota hota hai (Adaptive Learning)
mutation_strength = 0.5 if best_score < 80 else (0.1 if best_score < 95 else 0.02)

for _ in range(100):
    candidate = [w + random.uniform(-mutation_strength, mutation_strength) for w in best_weights]
    score, err = evaluate_weights(candidate)
    if score > best_candidate_score:
        best_candidate_score = score
        best_candidate_error = err
        best_candidate_weights = candidate
        promoted = True

# --- SAVE NEW BRAIN ---
old_score = best_score
if promoted:
    brain["weights"] = [round(w, 5) for w in best_candidate_weights]
    brain["best_score"] = best_candidate_score
    brain["best_error"] = best_candidate_error
    status = "PROMOTED"
    change_note = f"Improved accuracy from {old_score}% to {best_candidate_score}% (Error dropped to {best_candidate_error})"
else:
    status = "KEPT_BEST"
    change_note = f"Tested 100 new mutations; current version ({old_score}%) remained unbeaten."

brain["generation"] = current_gen
with open(BRAIN_FILE, "w") as f:
    json.dump(brain, f, indent=2)

# --- UPDATE DASHBOARD LOGS ---
try:
    with open(LOGS_FILE, "r") as f:
        logs = json.load(f)
except FileNotFoundError:
    logs = []

logs.insert(0, {
    "generation": current_gen,
    "time": now_str,
    "old_score": old_score,
    "new_score": brain["best_score"],
    "error": brain["best_error"],
    "status": status,
    "note": change_note,
    "weights": brain["weights"]
})

# Latest 100 logs rakho taaki dashboard fast rahe
logs = logs[:100]
with open(LOGS_FILE, "w") as f:
    json.dump(logs, f, indent=2)

print(f"Gen {current_gen} complete | Status: {status} | Score: {brain['best_score']}%")
