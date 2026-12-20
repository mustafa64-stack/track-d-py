def update_bkt(mastery, correct, learn=0.15, slip=0.10, guess=0.20):
    mastery = max(0.0, min(1.0, float(mastery)))
    learn = max(0.0, min(1.0, float(learn)))
    slip = max(0.0, min(1.0, float(slip)))
    guess = max(0.0, min(1.0, float(guess)))

    if correct:
        p_correct = mastery * (1 - slip) + (1 - mastery) * guess
        p_known = (mastery * (1 - slip)) / p_correct if p_correct > 0 else mastery
    else:
        p_wrong = mastery * slip + (1 - mastery) * (1 - guess)
        p_known = (mastery * slip) / p_wrong if p_wrong > 0 else mastery

    new_mastery = p_known + (1 - p_known) * learn

    return max(0.0, min(1.0, new_mastery))
