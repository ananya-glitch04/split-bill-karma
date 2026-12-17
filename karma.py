def assign_karma_titles(names: list, balances: dict) -> dict:
    """
    Assign karma titles to each person based on their spending behavior.
    """
    if not balances:
        return {name: "The Mystery Guest" for name in names}
    
    total_paid = sum(max(0, -b) for b in balances.values())
    total_consumed = sum(max(0, b) for b in balances.values())
    
    if total_paid == 0:
        return {name: "The Free Rider" for name in names}
    
    titles = {}
    
    for name in names:
        balance = balances.get(name, 0)
        
        if abs(balance) < 0.01:
            titles[name] = "The Balanced One"
        elif balance > 0:
            ratio = balance / total_paid if total_paid > 0 else 0
            
            if ratio > 0.5:
                titles[name] = "👑 The Generous Sponsor"
            elif ratio > 0.3:
                titles[name] = "💰 The Wallet Warrior"
            elif ratio > 0.15:
                titles[name] = "🤝 The Fair Share Hero"
            else:
                titles[name] = "☕ The Barely There"
        else:
            debt = abs(balance)
            ratio = debt / total_consumed if total_consumed > 0 else 0
            
            if ratio > 0.5:
                titles[name] = "🕵️ The 'I'll Pay You Tomorrow' Legend"
            elif ratio > 0.3:
                titles[name] = "🍕 The Bottomless Pit"
            elif ratio > 0.15:
                titles[name] = "📱 The 'Let Me UPI You' Procrastinator"
            else:
                titles[name] = "🍿 The Casual Grazer"
    
    return titles


def get_karma_summary(balances: dict) -> dict:
    """
    Get a summary of the karma distribution.
    """
    if not balances:
        return {"total_paid": 0, "total_consumed": 0, "balanced": 0, "generous": 0, "takers": 0}
    
    total_paid = sum(max(0, -b) for b in balances.values())
    total_consumed = sum(max(0, b) for b in balances.values())
    
    balanced = sum(1 for b in balances.values() if abs(b) < 0.01)
    generous = sum(1 for b in balances.values() if b > 0.01)
    takers = sum(1 for b in balances.values() if b < -0.01)
    
    return {
        "total_paid": round(total_paid, 2),
        "total_consumed": round(total_consumed, 2),
        "balanced": balanced,
        "generous": generous,
        "takers": takers
    }
