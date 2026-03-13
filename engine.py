import numpy as np
import scipy.optimize as opt
from typing import List, Tuple

def calculate_probability(ability: float, difficulty: float, discrimination: float = 1.0, guessing: float = 0.0) -> float:
    """
    IRT 3PL Model: P(theta) = c + (1 - c) / (1 + exp(-a * (theta - b)))
    where:
    theta = ability
    b = difficulty
    a = discrimination
    c = guessing
    """
    exponent = -discrimination * (ability - difficulty)
    return guessing + (1.0 - guessing) / (1.0 + np.exp(exponent))

def update_ability_score(current_ability: float, responses: List[Tuple[float, bool]]) -> float:
    """
    Updates the ability score using a simple Maximum Likelihood Estimation (MLE) approach.
    responses: List of (question_difficulty, is_correct)
    """
    if not responses:
        return current_ability

    def likelihood_function(theta):
        # We want to maximize the likelihood, so we minimize the negative log-likelihood
        log_likelihood = 0
        for b, correct in responses:
            p = calculate_probability(theta, b)
            # Add a small epsilon to avoid log(0)
            p = np.clip(p, 1e-9, 1 - 1e-9)
            if correct:
                log_likelihood += np.log(p)
            else:
                log_likelihood += np.log(1 - p)
        return -log_likelihood

    # Optimization to find theta that maximizes likelihood
    result = opt.minimize_scalar(likelihood_function, bounds=(-3.0, 3.0), method='bounded')
    
    # Map theta (IRT scale typically -3 to 3) back to our 0.1-1.0 scale if needed, 
    # but for now, we'll keep theta as is and potentially normalize it.
    # Let's simple clamp it for our prototype range if we use theta directly as difficulty target.
    new_ability = result.x
    
    # Normalize result.x from [-3, 3] to [0.1, 1.0] for easier match with question difficulty
    # (x - min) / (max - min) * (new_max - new_min) + new_min
    normalized_ability = (new_ability - (-3)) / (3 - (-3)) * (1.0 - 0.1) + 0.1
    return float(np.clip(normalized_ability, 0.1, 1.0))

def select_next_question_difficulty(ability_score: float, last_correct: bool = None) -> float:
    """
    Simple 1D adaptive logic:
    If last was correct, go up. If incorrect, go down.
    The goal is to match questions with P(correct) approx 0.5.
    """
    if last_correct is None:
        return ability_score
    
    adjustment = 0.1
    if last_correct:
        return min(ability_score + adjustment, 1.0)
    else:
        return max(ability_score - adjustment, 0.1)
