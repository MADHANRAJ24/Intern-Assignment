from engine import update_ability_score, select_next_question_difficulty

def test_engine():
    print("Testing Adaptive Engine Logic...")
    
    # Start at 0.5
    ability = 0.5
    print(f"Initial Ability: {ability}")
    
    # Simulation 1: All Correct
    print("\n--- Simulation 1: High Performer (All Correct) ---")
    responses = []
    current_ability = 0.5
    for i in range(5):
        next_diff = select_next_question_difficulty(current_ability, True if i > 0 else None)
        print(f"Q{i+1} target difficulty: {next_diff:.2f}")
        responses.append((next_diff, True))
        current_ability = update_ability_score(current_ability, responses)
        print(f"Updated Ability Score: {current_ability:.2f}")

    # Simulation 2: Mixed
    print("\n--- Simulation 2: Mixed Performer ---")
    responses = []
    current_ability = 0.5
    pattern = [True, False, True, False, True]
    for i, correct in enumerate(pattern):
        next_diff = select_next_question_difficulty(current_ability, pattern[i-1] if i > 0 else None)
        print(f"Q{i+1} target diff ({'Correct' if correct else 'Incorrect'}): {next_diff:.2f}")
        responses.append((next_diff, correct))
        current_ability = update_ability_score(current_ability, responses)
        print(f"Updated Ability Score: {current_ability:.2f}")

if __name__ == "__main__":
    test_engine()
