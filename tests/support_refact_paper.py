
import functools
from apriori_python import apriori
####################################################################################
## Example from paper:
## "A Fast Algorithm for Mining Temporal Association Rules Based on a New Definition" 
####################################################################################

# synthetic dataset: 10 transactions, 5 items
d = {1:['a','c','e'],
     2:['b','d'],
     3:['b','c'],
     4:['a','b','c','d'],
     5:['a','b'],
     6:['b','c'],
     7:['a','b'],
     8:['a','b','c','e'],
     9:['a','b','c'],
     10:['a','c','e']
     }     

# set minSup and minConf values
minSup = 0.65
minConf = 0.75

# set time constraint
tc = (2, 1)

# decorator for caching the result of our function using Least Recent Used (LRU) strategy
# Uses the value that is remembered the first time the function was run, avoiding repeated computations
@functools.lru_cache(maxsize=1280) # stores the 1280 recent values of the called function
def support_count_lt(ant:tuple, cons:tuple, tg:list):
    """
    ant: tuple of X1...Xp-1, where Xi is an itemset (tuple)
    cons: Xp is an itemset (tuple)
    tg: list of time constraints, len(tg) == p-1
    returns: support count of X1->X2...->Xp with time constraints tg,
             list of time where Xp happens
    """
    if len(ant) == 1:
        s, lt2 = support_lt(tuple(ant[0]), tuple(cons), tg[0])
    else:
        _, lt = support_count_lt(ant[0:-1], ant[-1], tg[0:-1])
        s = 0
        lt2 = []
        for tx in lt:
            ty = tx + tg[-1]
            if ty <= fin:
                if ty in d:
                    if set(cons).issubset(set(d[ty])):
                        s += 1
                        lt2.append(ty)
    return s, lt2        

        
def support_count(ant:tuple, cons:tuple, tg:list):
    """
    ant: tuple of X1...Xp-1, where Xi is an itemset (tuple)
    cons: Xp is an itemset (tuple)
    tg: list of time constraints, len(tg) == p-1
    returns: support count of X1->X2...->Xp with time constraints tg
    """
    return support_count_lt(tuple(ant), tuple(cons), tuple(tg))[0]

@functools.lru_cache(maxsize=128)
def support_lt(x, y, gap):
    """
    x: antecedent
    y: consequent
    gap: time distance
    returns: support count of x ->(gap) y, list of time where y happens gap-time after x happens
    """
    s = 0
    lt = []
    for tx in d.keys():
        ty = tx + gap
        if ty <= fin:
            if ty in d:
                # empty set is always subset of a set
                if set(y).issubset(set(d[ty])) and set(x).issubset(set(d[tx])):
                    s += 1
                    lt.append(ty)               
    return s,lt

def support(x, y, gap):
    """
    x: antecedent
    y: consequent
    gap: time distance
    returns: support count of x ->(gap) y
    """      
    return support_lt(x, y, gap)[0]


""" def minsup_k(k, tc):
    return support_count(tuple([() for i in range(len(tc))]), (), tc) / support_count(tuple([() for i in range(k)]), (), tc[:k]) """

def conf_rel(ant, cons, tc):
    return support_count(tuple(ant), tuple(cons), tc) / support_count(tuple(ant),(), tc)
    
def support_rel(ant, cons, tc):
    return support_count(tuple(ant), tuple(cons), tc)/support_count(tuple([() for i in range(len(tc))]), (), tc)
    
def print_rule(r):
    tabs = (max_len - len(r)) * (5*' ')
    space_filler = " " * 5
    for x in r[:-1]:
        print(x, '-> ', end='')
    print(r[-1], ' ', end='')
    print(f' {tabs}{tabs} sup = {support_rel(r[:-1], r[-1], tc[:len(r)-1]):.2%} {space_filler} conf = {conf_rel(r[:-1], r[-1], tc[:len(r)-1]):.2%}')

####################################################################################

if __name__ == "__main__":
    
    # get last date
    fin = max(d.keys())
    
    # calculate h^tc(ø,ø...,ø) -> 10 - (2+1)
    sum_t = support_count(tuple([() for i in range(len(tc))]), (), tc) # ((), ()), (), (2,1)
    print(f'Straightforward calculation: n - sum(t) = {len(d)} - {sum(tc)} = {len(d) - sum(tc)}')
    print(f"sum_t: {sum_t}\n")
    
    # Step 1
    Current_sup = minSup * (sum_t / len(d))

    itemSetList = list(d.values())
    # call apriori algorithm
    freqItemSet, _ = apriori(itemSetList, minSup=Current_sup , minConf = 1)
    ## freqItemSet is a dict {set size: set of itemsets having this size and sup >= Current_sup}
    print(f'Frequent itemsets: {freqItemSet}')
    
    # convert freqItemSet into F1 (list of all surviving itemsets)
    F1 = []
    for k in freqItemSet.keys():
        lpk = []
        for r in freqItemSet[k]:
            lpk.append(tuple(sorted(r)))
        F1.extend(lpk)
    
    print('******* F1 ********')
    print(f'Frequent Itemsets after Apropri with minSup {Current_sup:.2f}: {F1}')
    print(f'Number of Frequent Itemsets: {len(F1)}')
    print()
    
    k = 2

    # Step 2
    print('******* F2 ********')
    F2 = []
    for x in F1:
        for y in F1:
            if len(tc) == 1:
                if minSup*(support((),(),tc[0])/support((),(),tc[0])) <= support(tuple(x), tuple(y), tc[0])/support((), (), tc[0]):
                    print(f'{x} -> {y}')
                    F2.append((x,y))                
            else:
                #TODO: is support_count([(),()],(),tc[:2])/support((),(),tc[0]) == sum_t
                if minSup*(support_count([(),()],(),tc[:2])/support((),(),tc[0])) <= support(tuple(x), tuple(y), tc[0])/support((), (), tc[0]):
                    print(f'{x} -> {y}')
                    F2.append((x,y))
                
    
    print(f'Number rules F2: {len(F2)}')
    print()

    print('******* R1 sup ********')
    R1a = []
    for a in F2:
        if support(tuple(a[0]), tuple(a[1]), tc[0])/support((),(),tc[0]) >= minSup:
            R1a.append(a)
            print(f'{a[0]} -> {a[1]}')
    print()
    R = []
    
    print('********* R1 conf *********')
    for a in R1a:
        if support(tuple(a[0]), tuple(a[1]), tc[0])/support(tuple(a[0]), (), tc[0]) >= minConf:
            R.append(a)
            print(f'{a[0]} -> {a[1]}')
    print()
    
    Fk_1 = F2 
    while len(Fk_1) > 0 and k <= len(tc):
        Fk = []       
        print(f'********* R{str(k)} conf *********')
        for x in Fk_1:
            for y in F1:
                #sr = support_rel(x, y, tc[:k])
                sr = support_count(tuple(x), tuple(y), tc[:k]) / sum_t
                assert sr <= 1.0
                minsup_k = sum_t / support_count(tuple([() for i in range(k)]), (), tc[:k])
                if minSup * minsup_k <= sr:
                    Fk.append(tuple(list(x) + [y]))
                if sr >= minSup and conf_rel(x, y, tc[:k]) >= minConf:
                    R.append(tuple(list(x) + [y]))
        k += 1
        Fk_1 = Fk
    
    print()
    print('********* R *********')
    print(f"sup = {minSup:.2%}  conf = {minConf:.2%}   tc = {tc}")
    print()
    
    max_len = max(len(x) for x in R)
    for r in R:
        print_rule(r)
    print(f'Final number of rules: {len(R)}')
    print()
