from collections import defaultdict


def calculate_balances(pairs: list) -> dict:
    """
    Calculate net balance for each person.
    """
    balances = defaultdict(float)
    
    for payer, amount, split_among in pairs:
        if not split_among:
            continue
            
        share = amount / len(split_among)
        
        # Payer paid the full amount
        balances[payer] -= amount
        
        # Each person in split_among is owed their share
        for person in split_among:
            balances[person] += share
    
    # Round to 2 decimal places
    return {k: round(v, 2) for k, v in balances.items()}


def min_transactions(balances: dict) -> list:
    """
    Find minimum number of transactions to settle all debts.
    """
    bal = dict(balances)
    
    # Remove people with zero balance
    bal = {k: v for k, v in bal.items() if abs(v) > 0.001}
    
    transactions = []
    
    while len(bal) > 1:
        debtor = min(bal, key=bal.get)
        creditor = max(bal, key=bal.get)
        
        transaction_amount = min(abs(bal[debtor]), bal[creditor])
        transaction_amount = round(transaction_amount, 2)
        
        if transaction_amount > 0.001:
            transactions.append((debtor, creditor, transaction_amount))
        
        bal[debtor] = round(bal[debtor] + transaction_amount, 2)
        bal[creditor] = round(bal[creditor] - transaction_amount, 2)
        
        if abs(bal[debtor]) < 0.001:
            del bal[debtor]
        if abs(bal[creditor]) < 0.001:
            del bal[creditor]
    
    return transactions


def simplify_transactions(transactions: list) -> list:
    """
    Combine transactions between the same pair of people.
    """
    combined = defaultdict(float)
    
    for debtor, creditor, amount in transactions:
        key = (debtor, creditor)
        combined[key] += amount
    
    result = []
    for (debtor, creditor), amount in combined.items():
        result.append((debtor, creditor, round(amount, 2)))
    
    return result
