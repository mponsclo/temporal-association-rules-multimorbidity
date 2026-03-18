import argparse
import logging

# Module-level globals used by support functions.
# Callers must set mining_utils.dic and mining_utils.fin before calling support functions.
dic = None
fin = None


def setup_logger(name):
    """Configure and return a logger with standard formatting."""
    logger = logging.getLogger(name)
    logger.setLevel(level=logging.DEBUG)
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s %(levelname)s - %(message)s', datefmt="%Y-%m-%d T %H:%M:%S")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def support_count_lt(ant, cons, tg):
    """
    ant: tuple of X1...Xp-1, where Xi is an itemset (tuple)
    cons: Xp is an itemset (tuple)
    tg: list of time constraints, len(tg) == p-1
    returns: support count of X1->X2...->Xp with time constraints tg,
             list of time where Xp happens,
             list of time where X1 happens
    """
    if len(ant) == 1:
        s, lt2, ls2, time_gaps = support_lt(tuple(ant[0]), tuple(cons), tg[0])
    else:
        _, lt, ls2, time_gaps = support_count_lt(ant[0:-1], ant[-1], tg[0:-1])
        s = 0
        lt2 = []
        for tx in lt:
            ty = tx + tg[-1]
            if ty <= fin:
                if ty in dic:
                    if set(cons).issubset(set(dic[ty])):
                        s = s + 1
                        lt2.append(ty)
                        time_gaps.append(tg[-1])
    return s, lt2, ls2, time_gaps


def support_count_lt_interval(ant, cons, T):
    """
    ant:  tuple of X1...Xp-1, where Xi is an itemset (tuple)
    cons: tuple of Xp is an itemset (tuple)
    T: list of intervals
    returns: support count of X1->(T1) X2->(T2) X3...->(Tp-1) Xp with time constraints over all Ti in T,
             list of time where Xp happens,
             list of time where X1 happens
    """
    if len(T) == 1:
        start_time = set()
        lt = []
        ls = []
        t_gaps = []
        interval = T[0]
        for tc in range(interval[0], interval[1]+1):
            s, lt2, ls2, time_gaps = support_count_lt(ant, cons, tuple([tc]))
            lt.append(lt2)
            ls.append(ls2)
            t_gaps.append(time_gaps)
            start_time = start_time.union(ls2)
    else:
        _, time_gaps, lt2, ls2 = support_count_lt_interval(ant[0:-1], ant[-1], T[0:-1])
        start_time = set()
        lt = []
        ls = []
        t_gaps = []
        interval = T[-1]
        for tc in range(interval[0], interval[1]+1):
            lt_aux = []
            ls_aux = []
            tt_gaps = []
            for i, tx in enumerate(lt2):
                for j, end_time in enumerate(tx):
                    ty = end_time + tc
                    if ty <= fin:
                        if ty in dic:
                            if set(cons).issubset(set(dic[ty])):
                                lt_aux.append(ty)
                                ls_aux.append(ls2[i][j])
                                tt_gaps.append(tc)
                                start_time = start_time.union([ls2[i][j]])
            lt.append(lt_aux)
            ls.append(ls_aux)
            t_gaps.append(tt_gaps)

    return len(start_time), t_gaps, lt, ls


def support_count_interval(ant, cons, T):
    return support_count_lt_interval(ant, cons, T)[0:2]


def support_lt(x, y, gap):
    """
    x: antecedent
    y: consequent
    gap: time distance
    returns: support count of x ->(gap) y,
             list of time where y happens gap-time after x happens,
             list of time where x happens gap-time before y happens,
    """
    s = 0
    lt = []
    ls = []
    time_gaps = []
    for tx in dic.keys():
        ty = tx + gap
        if ty <= fin:
            if ty in dic:
                if set(y).issubset(set(dic[ty])) and set(x).issubset(set(dic[tx])):
                    s += 1
                    lt.append(ty)
                    ls.append(tx)
                    time_gaps.append(gap)
    return s, lt, ls, time_gaps


def build_row(r, sc, gg):
    'Function to process the values for the columns of the resulting dataframe'
    support_rule = sc[0]
    conf_rule = sc[1]
    lift = sc[2]
    lev = sc[3]
    rrc = sc[4]
    avg_gap = gg
    s = ""
    for x in r[:-1]:
        s += f'{x} -> '
    s += f'{r[-1]}'
    return s, support_rule, conf_rule, lift, lev, rrc, avg_gap


def format_final_consequent(lst: list):
    'Function to select only cim10 instances from frequent Itemsets list'
    final_list = []
    for tup in lst:
        presence = True
        for x in tup:
            if 'cim10' not in x:
                presence = False
        if presence:
            final_list.append(tup)
    return final_list


def checker_argparse(value) -> float:
    'Function to check the input range available for minSup and minConf [0-1]'
    num = float(value)
    if num < 0.0 or num > 1.0:
        raise argparse.ArgumentTypeError('Invalid argument. Value should be between 0 and 1')
    return num
